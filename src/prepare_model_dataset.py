import csv
from collections import defaultdict
from pathlib import Path


# Project folders
PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

INPUT_FILE = (
    PROCESSED_DIR / "all_segment_network_data.csv"
)

OUTPUT_FILE = (
    PROCESSED_DIR / "model_ready_next_bitrate.csv"
)


def is_true(value):
    """Check whether a value means True."""

    return str(value).strip().lower() in [
        "true",
        "1",
        "yes",
    ]


def to_number(value):
    """Convert text to a number."""

    if value is None:
        return None

    value = str(value).strip()

    if value == "":
        return None

    try:
        return float(value)

    except ValueError:
        return None


if not INPUT_FILE.exists():
    raise FileNotFoundError(
        "The full matched dataset was not found. "
        "Run match_all_network_data.py first."
    )


print("=" * 70)
print("PREPARING MODEL DATASET")
print("=" * 70)


# Load all segment rows
all_rows = []

with INPUT_FILE.open(
    "r",
    encoding="utf-8",
    newline="",
) as file:

    reader = csv.DictReader(file)

    for row in reader:
        all_rows.append(row)

print(f"Input segments: {len(all_rows)}")


# Put rows from the same experiment together
experiments = defaultdict(list)

for row in all_rows:
    experiment_key = row.get(
        "experiment_key",
        "",
    ).strip()

    if experiment_key != "":
        experiments[experiment_key].append(row)

print(f"Experiments found: {len(experiments)}")


# Columns that must contain numbers
required_number_columns = [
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
skipped_missing_values = 0
skipped_nonconsecutive = 0


for experiment_key in experiments:
    experiment_rows = experiments[experiment_key]

    # Put the segments in their correct order
    experiment_rows.sort(
        key=lambda row: int(
            float(row["segment_number"])
        )
    )

    # Use the current segment to predict the next segment
    for position in range(len(experiment_rows) - 1):
        current_row = experiment_rows[position]
        next_row = experiment_rows[position + 1]

        current_number = int(
            float(current_row["segment_number"])
        )

        next_number = int(
            float(next_row["segment_number"])
        )

        # The two segments must follow each other
        if next_number != current_number + 1:
            skipped_nonconsecutive += 1
            continue

        # The current segment needs network data
        if not is_true(
            current_row.get("network_match_found")
        ):
            skipped_unmatched += 1
            continue

        values = {}
        missing_value_found = False

        for column in required_number_columns:
            number = to_number(
                current_row.get(column)
            )

            if number is None:
                missing_value_found = True
                break

            values[column] = number

        next_bitrate = to_number(
            next_row.get("selected_bitrate_kbps")
        )

        if next_bitrate is None:
            missing_value_found = True

        if missing_value_found:
            skipped_missing_values += 1
            continue

        model_row = {
            "experiment_key": experiment_key,
            "algorithm": current_row.get(
                "algorithm",
                "",
            ),
            "nodeid": current_row.get(
                "nodeid",
                "",
            ),
            "interface": current_row.get(
                "interface",
                "",
            ),
            "network_operator": current_row.get(
                "network_operator",
                "",
            ),
            "current_segment_number":
                current_number,
            "current_bitrate_kbps":
                values["selected_bitrate_kbps"],
            "current_segment_size_bytes":
                values["segment_size_bytes"],
            "current_download_duration_seconds":
                values["download_duration_seconds"],
            "current_throughput_kbps":
                values["estimated_throughput_kbps"],
            "current_network_gap_seconds":
                values["network_time_gap_seconds"],
            "band":
                values["band"],
            "frequency":
                values["frequency"],
            "rsrp":
                values["rsrp"],
            "rsrq":
                values["rsrq"],
            "rssi":
                values["rssi"],
            "next_segment_number":
                next_number,
            "next_bitrate_kbps":
                next_bitrate,
        }

        model_rows.append(model_row)


# Save the model-ready dataset
column_names = [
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

with OUTPUT_FILE.open(
    "w",
    encoding="utf-8",
    newline="",
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=column_names,
    )

    writer.writeheader()
    writer.writerows(model_rows)


# Check the target bitrate values
target_bitrates = set()

for row in model_rows:
    target_bitrates.add(
        row["next_bitrate_kbps"]
    )


print()
print("=" * 70)
print("RESULTS")
print("=" * 70)

print(f"Model-ready rows: {len(model_rows)}")
print(f"Target bitrate levels: {len(target_bitrates)}")
print(f"Skipped unmatched rows: {skipped_unmatched}")
print(
    f"Skipped rows with missing values: "
    f"{skipped_missing_values}"
)
print(
    f"Skipped nonconsecutive segments: "
    f"{skipped_nonconsecutive}"
)
print(f"Output file: {OUTPUT_FILE}")

print("\nTarget bitrate values:")

for bitrate in sorted(target_bitrates):
    print(f"  {bitrate:.3f} kbps")

print("\nModel dataset preparation completed.")