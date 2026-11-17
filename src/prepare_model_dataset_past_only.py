import csv
import math
from collections import defaultdict
from pathlib import Path


# Project folders
project_folder = Path(__file__).resolve().parents[1]
processed_folder = project_folder / "data" / "processed"

input_file = (
    processed_folder / "all_segment_network_data_past_only.csv"
)

output_file = (
    processed_folder / "model_ready_next_bitrate_past_only.csv"
)


def to_number(value):
    # Return None for missing or invalid numbers
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None

    if not math.isfinite(number):
        return None

    return number


def is_matched(value):
    return str(value).strip().lower() in ["true", "1", "yes"]


if not input_file.exists():
    raise FileNotFoundError(
        "Run match_network_data_past_only.py first."
    )


# Load the segment records
with input_file.open(
    "r",
    encoding="utf-8-sig",
    newline="",
) as file:
    reader = csv.DictReader(file)
    all_rows = list(reader)

print("PREPARING PAST-ONLY MODEL DATASET")
print("Input segments:", len(all_rows))


# Group segments by experiment
experiments = defaultdict(list)

for row in all_rows:
    key = row["experiment_key"].strip()

    if key:
        experiments[key].append(row)

print("Input experiments:", len(experiments))


# These values must be available for the current segment
number_columns = [
    "selected_bitrate_kbps",
    "segment_size_bytes",
    "download_duration_seconds",
    "estimated_throughput_kbps",
    "network_time_gap_seconds",
    "band",
    "frequency",
    "rsrp",
    "rsrq",
    "rssi",
]

model_rows = []

skipped_unmatched = 0
skipped_missing = 0
skipped_nonconsecutive = 0

seen_segments = set()


for key, rows in experiments.items():
    rows.sort(
        key=lambda row: int(float(row["segment_number"]))
    )

    # Check that each segment appears only once
    for row in rows:
        segment_number = int(float(row["segment_number"]))
        segment_key = (key, segment_number)

        if segment_key in seen_segments:
            raise ValueError(
                f"Duplicate segment: {key}, segment {segment_number}"
            )

        seen_segments.add(segment_key)

    for position in range(len(rows) - 1):
        current = rows[position]
        following = rows[position + 1]

        current_number = int(float(current["segment_number"]))
        next_number = int(float(following["segment_number"]))

        # Only pair consecutive segments
        if next_number != current_number + 1:
            skipped_nonconsecutive += 1
            continue

        if not is_matched(current["network_match_found"]):
            skipped_unmatched += 1
            continue

        completion_time = to_number(
            current.get("download_timestamp")
        )

        network_time = to_number(
            current.get("network_timestamp")
        )

        if completion_time is None or network_time is None:
            skipped_missing += 1
            continue

        # Stop if the matching file contains future information
        age = completion_time - network_time

        if age < 0 or age > 15:
            raise ValueError(
                f"Invalid network timing: {key}, "
                f"segment {current_number}, age {age}"
            )

        values = {}

        for column in number_columns:
            values[column] = to_number(current.get(column))

        next_bitrate = to_number(
            following.get("selected_bitrate_kbps")
        )

        if (
            any(value is None for value in values.values())
            or next_bitrate is None
        ):
            skipped_missing += 1
            continue

        if values["download_duration_seconds"] <= 0:
            raise ValueError(
                f"Invalid download duration: {key}, "
                f"segment {current_number}"
            )

        model_rows.append({
            "experiment_key": key,
            "algorithm": current["algorithm"],
            "nodeid": current["nodeid"],
            "interface": current["interface"],
            "network_operator": current["network_operator"],
            "current_segment_number": current_number,
            "current_bitrate_kbps":
                values["selected_bitrate_kbps"],
            "current_segment_size_bytes":
                values["segment_size_bytes"],
            "current_download_duration_seconds":
                values["download_duration_seconds"],
            "current_throughput_kbps":
                values["estimated_throughput_kbps"],
            "current_network_gap_seconds": age,
            "band": values["band"],
            "frequency": values["frequency"],
            "rsrp": values["rsrp"],
            "rsrq": values["rsrq"],
            "rssi": values["rssi"],
            "next_segment_number": next_number,
            "next_bitrate_kbps": next_bitrate,
        })


columns = [
    "experiment_key",
    "algorithm",
    "nodeid",
    "interface",
    "network_operator",
    "current_segment_number",
    "current_bitrate_kbps",
    "current_segment_size_bytes",
    "current_download_duration_seconds",
    "current_throughput_kbps",
    "current_network_gap_seconds",
    "band",
    "frequency",
    "rsrp",
    "rsrq",
    "rssi",
    "next_segment_number",
    "next_bitrate_kbps",
]


# Save the corrected dataset
with output_file.open(
    "w",
    encoding="utf-8",
    newline="",
) as file:
    writer = csv.DictWriter(file, fieldnames=columns)
    writer.writeheader()
    writer.writerows(model_rows)


experiment_keys = {
    row["experiment_key"] for row in model_rows
}

bitrates = {
    row["next_bitrate_kbps"] for row in model_rows
}

print("\nRESULTS")
print("Model-ready rows:", len(model_rows))
print("Unique experiments:", len(experiment_keys))
print("Target bitrate levels:", len(bitrates))
print("Skipped unmatched rows:", skipped_unmatched)
print("Skipped rows with missing values:", skipped_missing)
print("Skipped nonconsecutive segments:", skipped_nonconsecutive)
print("Future measurements used: 0")
print("Output file:", output_file)