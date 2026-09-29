import csv
import sqlite3

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

STREAMING_PATH = (
    PROCESSED_DIR / "all_streaming_segments.csv"
)

OUTPUT_PATH = (
    PROCESSED_DIR / "all_segment_network_data.csv"
)

DATABASE_PATH = (
    PROCESSED_DIR / "temporary_network_index.db"
)

if not STREAMING_PATH.exists():
    raise FileNotFoundError(
        "Run build_all_streaming_segments.py first."
    )

metadata_files = list(
    RAW_DATA_DIR.rglob(
        "monroe-metadata-device-modem.csv"
    )
)

if not metadata_files:
    raise FileNotFoundError(
        "Network metadata file was not found."
    )

metadata_path = max(
    metadata_files,
    key=lambda path: path.stat().st_size
)

print("=" * 70)
print("MATCHING ALL SEGMENTS WITH NETWORK DATA")
print("=" * 70)

print(f"\nStreaming file: {STREAMING_PATH}")
print(f"Network file: {metadata_path}")

# Load all streaming segments
streaming_rows = []

with STREAMING_PATH.open(
    "r",
    encoding="utf-8",
    newline=""
) as file:

    reader = csv.DictReader(file)

    for row in reader:
        streaming_rows.append(row)

print(f"\nStreaming segments loaded: {len(streaming_rows)}")

required_nodes = {
    int(float(row["nodeid"]))
    for row in streaming_rows
    if row["nodeid"]
}

required_interfaces = {
    row["interface"].strip()
    for row in streaming_rows
    if row["interface"]
}

print(f"Required nodes: {sorted(required_nodes)}")
print(
    "Required interfaces: "
    f"{sorted(required_interfaces)}"
)

# Create a temporary SQLite network index
connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

cursor.execute("DROP TABLE IF EXISTS network")

cursor.execute(
    """
    CREATE TABLE network (
        timestamp REAL,
        nodeid INTEGER,
        internalinterface TEXT,
        operator TEXT,
        band TEXT,
        frequency TEXT,
        cid TEXT,
        rsrp TEXT,
        rsrq TEXT,
        rssi TEXT
    )
    """
)

print("\nLoading network metadata...")

insert_query = """
    INSERT INTO network (
        timestamp,
        nodeid,
        internalinterface,
        operator,
        band,
        frequency,
        cid,
        rsrp,
        rsrq,
        rssi
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

batch = []
network_rows_loaded = 0

with metadata_path.open(
    "r",
    encoding="utf-8",
    newline=""
) as file:

    reader = csv.DictReader(file)

    for row_number, row in enumerate(reader, start=1):

        try:
            nodeid = int(float(row["nodeid"]))
            timestamp = float(row["timestamp"])
            interface = row["internalinterface"].strip()

        except (ValueError, TypeError, AttributeError):
            continue

        if nodeid not in required_nodes:
            continue

        if interface not in required_interfaces:
            continue

        batch.append(
            (
                timestamp,
                nodeid,
                interface,
                row.get("operator"),
                row.get("band"),
                row.get("frequency"),
                row.get("cid"),
                row.get("rsrp"),
                row.get("rsrq"),
                row.get("rssi")
            )
        )

        if len(batch) >= 10000:
            cursor.executemany(insert_query, batch)
            connection.commit()

            network_rows_loaded += len(batch)
            batch = []

            print(
                f"Network rows loaded: "
                f"{network_rows_loaded}"
            )

if batch:
    cursor.executemany(insert_query, batch)
    connection.commit()
    network_rows_loaded += len(batch)

print(
    f"Total relevant network rows: "
    f"{network_rows_loaded}"
)

print("\nCreating time index...")

cursor.execute(
    """
    CREATE INDEX network_lookup_index
    ON network (
        nodeid,
        internalinterface,
        timestamp
    )
    """
)

connection.commit()

print("Index created.")
print("\nMatching video segments...")

nearest_query = """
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
      AND internalinterface = ?
      AND timestamp BETWEEN ? AND ?
    ORDER BY ABS(timestamp - ?)
    LIMIT 1
"""

combined_rows = []
matched_count = 0
unmatched_count = 0
matching_gaps = []

for index, streaming_row in enumerate(
    streaming_rows,
    start=1
):
    nodeid = int(float(streaming_row["nodeid"]))
    interface = streaming_row["interface"].strip()
    download_timestamp = float(
        streaming_row["download_timestamp"]
    )

    cursor.execute(
        nearest_query,
        (
            nodeid,
            interface,
            download_timestamp - 15,
            download_timestamp + 15,
            download_timestamp
        )
    )

    network_match = cursor.fetchone()

    combined_row = dict(streaming_row)

    if network_match is None:
        unmatched_count += 1

        combined_row.update(
            {
                "network_timestamp": "",
                "network_operator": "",
                "band": "",
                "frequency": "",
                "cid": "",
                "rsrp": "",
                "rsrq": "",
                "rssi": "",
                "network_time_gap_seconds": "",
                "network_match_found": False
            }
        )

    else:
        network_timestamp = network_match[0]

        time_gap = abs(
            network_timestamp - download_timestamp
        )

        matched_count += 1
        matching_gaps.append(time_gap)

        combined_row.update(
            {
                "network_timestamp":
                    network_timestamp,
                "network_operator":
                    network_match[1],
                "band": network_match[2],
                "frequency": network_match[3],
                "cid": network_match[4],
                "rsrp": network_match[5],
                "rsrq": network_match[6],
                "rssi": network_match[7],
                "network_time_gap_seconds":
                    time_gap,
                "network_match_found": True
            }
        )

    combined_rows.append(combined_row)

    if index % 5000 == 0:
        print(
            f"Matched {index} of "
            f"{len(streaming_rows)} segments"
        )

connection.close()

if combined_rows:
    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=combined_rows[0].keys()
        )

        writer.writeheader()
        writer.writerows(combined_rows)

match_percentage = (
    matched_count / len(combined_rows) * 100
    if combined_rows
    else 0
)

print("\n" + "=" * 70)
print("RESULTS")
print("=" * 70)

print(f"Total segments: {len(combined_rows)}")
print(f"Matched segments: {matched_count}")
print(f"Unmatched segments: {unmatched_count}")

print(
    f"Network match percentage: "
    f"{match_percentage:.2f}%"
)

if matching_gaps:
    average_gap = (
        sum(matching_gaps) / len(matching_gaps)
    )

    print(
        f"Average matching gap: "
        f"{average_gap:.2f} seconds"
    )

    print(
        f"Largest matching gap: "
        f"{max(matching_gaps):.2f} seconds"
    )

print(f"Output file: {OUTPUT_PATH}")
print("\nNetwork matching completed.")