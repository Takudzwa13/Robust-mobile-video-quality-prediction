import csv
import math
import sqlite3
from pathlib import Path


# Find the project folders
project_folder = Path(__file__).resolve().parents[1]
raw_folder = project_folder / "data" / "raw"
processed_folder = project_folder / "data" / "processed"

streaming_file = processed_folder / "all_streaming_segments.csv"

output_file = (
    processed_folder / "all_segment_network_data_past_only.csv"
)

database_file = (
    processed_folder / "temporary_network_index_past_only.db"
)

maximum_gap = 15


# Check the input files
if not streaming_file.exists():
    raise FileNotFoundError(
        "all_streaming_segments.csv was not found."
    )

metadata_files = list(
    raw_folder.rglob("monroe-metadata-device-modem.csv")
)

if not metadata_files:
    raise FileNotFoundError(
        "The network metadata CSV was not found."
    )

metadata_file = max(
    metadata_files,
    key=lambda file: file.stat().st_size,
)


# Load the streaming rows
with streaming_file.open(
    "r",
    encoding="utf-8-sig",
    newline="",
) as file:
    streaming_rows = list(csv.DictReader(file))

if not streaming_rows:
    raise ValueError("The streaming CSV has no rows.")

required_nodes = set()
required_interfaces = set()

for row in streaming_rows:
    required_nodes.add(int(float(row["nodeid"])))
    required_interfaces.add(row["interface"].strip())

print("MATCHING NETWORK DATA USING PAST MEASUREMENTS")
print("Streaming rows:", len(streaming_rows))
print("Network file:", metadata_file)
print("Maximum measurement age:", maximum_gap, "seconds")


# Build a separate network index
connection = sqlite3.connect(database_file)

try:
    cursor = connection.cursor()

    cursor.execute("DROP TABLE IF EXISTS network")

    cursor.execute("""
        CREATE TABLE network (
            timestamp REAL,
            nodeid INTEGER,
            interface TEXT,
            operator TEXT,
            band TEXT,
            frequency TEXT,
            cid TEXT,
            rsrp TEXT,
            rsrq TEXT,
            rssi TEXT
        )
    """)

    insert_query = """
        INSERT INTO network
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    batch = []
    loaded_rows = 0

    print("\nLoading network measurements...")

    with metadata_file.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        reader = csv.DictReader(file)

        required_columns = {
            "nodeid",
            "timestamp",
            "internalinterface",
        }

        if not required_columns.issubset(
            set(reader.fieldnames or [])
        ):
            raise ValueError(
                "Network CSV is missing required columns: "
                "nodeid, timestamp or internalinterface."
            )

        for row in reader:
            try:
                node = int(float(row["nodeid"]))
                timestamp = float(row["timestamp"])
                interface = row["internalinterface"].strip()

            except (ValueError, TypeError, AttributeError):
                continue

            if not math.isfinite(timestamp):
                continue

            if node not in required_nodes:
                continue

            if interface not in required_interfaces:
                continue

            batch.append((
                timestamp,
                node,
                interface,
                row.get("operator", ""),
                row.get("band", ""),
                row.get("frequency", ""),
                row.get("cid", ""),
                row.get("rsrp", ""),
                row.get("rsrq", ""),
                row.get("rssi", ""),
            ))

            if len(batch) >= 10000:
                cursor.executemany(insert_query, batch)
                connection.commit()

                loaded_rows += len(batch)
                batch = []

                print("Network rows loaded:", loaded_rows)

    if batch:
        cursor.executemany(insert_query, batch)
        connection.commit()
        loaded_rows += len(batch)

    print("Total relevant network rows:", loaded_rows)

    cursor.execute("""
        CREATE INDEX network_lookup
        ON network (nodeid, interface, timestamp)
    """)

    connection.commit()


    # Choose the latest measurement at or before completion
    match_query = """
        SELECT
            timestamp,
            operator,
            band,
            frequency,
            cid,
            rsrp,
            rsrq,
            rssi
        FROM network
        WHERE nodeid = ?
          AND interface = ?
          AND timestamp BETWEEN ? AND ?
        ORDER BY timestamp DESC, rowid ASC
        LIMIT 1
    """

    network_columns = [
        "network_timestamp",
        "network_operator",
        "band",
        "frequency",
        "cid",
        "rsrp",
        "rsrq",
        "rssi",
        "network_time_gap_seconds",
        "network_match_found",
    ]

    output_columns = list(streaming_rows[0].keys())

    for column in network_columns:
        if column not in output_columns:
            output_columns.append(column)

    matched_count = 0
    unmatched_count = 0
    gaps = []

    print("\nMatching segments...")

    with output_file.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=output_columns,
        )

        writer.writeheader()

        for number, row in enumerate(streaming_rows, start=1):
            node = int(float(row["nodeid"]))
            interface = row["interface"].strip()
            completion_time = float(row["download_timestamp"])

            if not math.isfinite(completion_time):
                raise ValueError(
                    f"Invalid download timestamp in row {number}."
                )

            cursor.execute(
                match_query,
                (
                    node,
                    interface,
                    completion_time - maximum_gap,
                    completion_time,
                ),
            )

            measurement = cursor.fetchone()
            combined_row = dict(row)

            # Keep unmatched segments in the output
            for column in network_columns:
                combined_row[column] = ""

            combined_row["network_match_found"] = False

            if measurement is None:
                unmatched_count += 1

            else:
                network_time = measurement[0]
                gap = completion_time - network_time

                if not 0 <= gap <= maximum_gap:
                    raise ValueError(
                        "A network measurement is outside "
                        "the allowed past-time window."
                    )

                combined_row.update({
                    "network_timestamp": network_time,
                    "network_operator": measurement[1],
                    "band": measurement[2],
                    "frequency": measurement[3],
                    "cid": measurement[4],
                    "rsrp": measurement[5],
                    "rsrq": measurement[6],
                    "rssi": measurement[7],
                    "network_time_gap_seconds": gap,
                    "network_match_found": True,
                })

                matched_count += 1
                gaps.append(gap)

            writer.writerow(combined_row)

            if number % 5000 == 0:
                print(
                    f"Processed {number} of "
                    f"{len(streaming_rows)} segments"
                )

finally:
    connection.close()


# Show the matching summary
percentage = matched_count / len(streaming_rows) * 100

print("\nRESULTS")
print("Total segments:", len(streaming_rows))
print("Matched segments:", matched_count)
print("Unmatched segments:", unmatched_count)
print(f"Match percentage: {percentage:.2f}%")

if gaps:
    print(f"Average measurement age: {sum(gaps) / len(gaps):.2f} seconds")
    print(f"Oldest measurement age: {max(gaps):.2f} seconds")

print("Future measurements used: 0")
print("Output file:", output_file)
print("\nPast-only network matching completed.")