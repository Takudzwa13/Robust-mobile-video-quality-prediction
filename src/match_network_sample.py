import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

metadata_files = list(
    RAW_DATA_DIR.rglob("monroe-metadata-device-modem.csv")
)

if not metadata_files:
    raise FileNotFoundError(
        "monroe-metadata-device-modem.csv was not found."
    )

metadata_path = metadata_files[0]

# Experiment 609986 information
NODE_ID = "356"
INTERFACE = "op0"

# Assume the recorded experiment time is UTC
experiment_start = datetime(
    2018, 2, 20, 14, 27, 8, tzinfo=timezone.utc
)

# Include a small margin before and after the experiment
window_start = experiment_start - timedelta(seconds=10)
window_end = experiment_start + timedelta(minutes=4)

start_timestamp = window_start.timestamp()
end_timestamp = window_end.timestamp()

selected_columns = [
    "timestamp",
    "datetime_utc",
    "nodeid",
    "internalinterface",
    "operator",
    "band",
    "frequency",
    "cid",
    "rsrp",
    "rsrq",
    "rssi",
]

matched_rows = []

print("=" * 70)
print("MATCHING EXPERIMENT 609986 WITH NETWORK METADATA")
print("=" * 70)
print(f"Node: {NODE_ID}")
print(f"Interface: {INTERFACE}")
print(f"Window start: {window_start}")
print(f"Window end: {window_end}")

with metadata_path.open(
    "r", encoding="utf-8", errors="replace", newline=""
) as file:
    reader = csv.DictReader(file)

    for row in reader:
        if row.get("nodeid") != NODE_ID:
            continue

        if row.get("internalinterface") != INTERFACE:
            continue

        try:
            timestamp = float(row["timestamp"])
        except (ValueError, TypeError):
            continue

        if start_timestamp <= timestamp <= end_timestamp:
            matched_row = {
                "timestamp": timestamp,
                "datetime_utc": datetime.fromtimestamp(
                    timestamp, tz=timezone.utc
                ).isoformat(),
                "nodeid": row.get("nodeid"),
                "internalinterface": row.get("internalinterface"),
                "operator": row.get("operator"),
                "band": row.get("band"),
                "frequency": row.get("frequency"),
                "cid": row.get("cid"),
                "rsrp": row.get("rsrp"),
                "rsrq": row.get("rsrq"),
                "rssi": row.get("rssi"),
            }

            matched_rows.append(matched_row)

output_path = OUTPUT_DIR / "experiment_609986_network.csv"

with output_path.open(
    "w", encoding="utf-8", newline=""
) as file:
    writer = csv.DictWriter(
        file, fieldnames=selected_columns
    )
    writer.writeheader()
    writer.writerows(matched_rows)

print(f"\nMatched network rows: {len(matched_rows)}")
print(f"Output file: {output_path}")

if matched_rows:
    print("\nFirst five matched rows:")

    for row in matched_rows[:5]:
        print(row)

    print("\nFirst matched time:")
    print(matched_rows[0]["datetime_utc"])

    print("\nLast matched time:")
    print(matched_rows[-1]["datetime_utc"])
else:
    print("\nNo matching records were found.")
    print("The timestamp timezone may need adjustment.")

print("\nMatching completed.")