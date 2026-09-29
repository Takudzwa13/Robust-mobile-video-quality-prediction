import csv
from collections import Counter
from pathlib import Path
from statistics import mean, median


# Project folders
PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

DATA_FILE = (
    PROCESSED_DIR / "all_segment_network_data.csv"
)


def convert_to_number(value):
    """Convert text into a number."""

    if value is None:
        return None

    value = str(value).strip()

    if value == "":
        return None

    try:
        return float(value)

    except ValueError:
        return None


def is_true(value):
    """Check whether a value means True."""

    return str(value).strip().lower() in [
        "true",
        "1",
        "yes",
    ]


def show_numerical_summary(name, values, unit=""):
    """Display simple statistics."""

    clean_values = []

    for value in values:
        number = convert_to_number(value)

        if number is not None:
            clean_values.append(number)

    if len(clean_values) == 0:
        print(f"{name}: no values found")
        return

    print(f"{name}:")
    print(f"  Count: {len(clean_values)}")
    print(f"  Mean: {mean(clean_values):.2f} {unit}")
    print(f"  Median: {median(clean_values):.2f} {unit}")
    print(f"  Minimum: {min(clean_values):.2f} {unit}")
    print(f"  Maximum: {max(clean_values):.2f} {unit}")


if not DATA_FILE.exists():
    raise FileNotFoundError(
        "The matched dataset was not found. "
        "Run match_all_network_data.py first."
    )


# Load the final dataset
rows = []

with DATA_FILE.open(
    "r",
    encoding="utf-8",
    newline="",
) as file:

    reader = csv.DictReader(file)

    for row in reader:
        rows.append(row)


print("=" * 70)
print("CORRECTED FULL DATASET INSPECTION")
print("=" * 70)

print(f"\nDataset file: {DATA_FILE}")
print(f"Total segments: {len(rows)}")


# Count unique experiments
experiment_keys = set()

for row in rows:
    experiment_key = row.get(
        "experiment_key",
        "",
    ).strip()

    if experiment_key != "":
        experiment_keys.add(experiment_key)

print(f"Unique experiments: {len(experiment_keys)}")


# Count network matches
matched_rows = []
unmatched_rows = []

for row in rows:
    if is_true(row.get("network_match_found")):
        matched_rows.append(row)
    else:
        unmatched_rows.append(row)

print(f"Matched network rows: {len(matched_rows)}")
print(f"Unmatched network rows: {len(unmatched_rows)}")

if len(rows) > 0:
    match_percentage = (
        len(matched_rows) / len(rows) * 100
    )
else:
    match_percentage = 0

print(
    f"Network match percentage: "
    f"{match_percentage:.2f}%"
)


# Count missing bitrate values
missing_bitrates = 0

for row in rows:
    bitrate = convert_to_number(
        row.get("selected_bitrate_kbps")
    )

    if bitrate is None:
        missing_bitrates += 1

print(f"Missing bitrate values: {missing_bitrates}")


# Count segments for each algorithm
algorithm_counts = Counter()

for row in rows:
    algorithm = row.get(
        "algorithm",
        "unknown",
    ).strip().lower()

    algorithm_counts[algorithm] += 1

print("\nSEGMENTS BY ALGORITHM")
print("-" * 70)

for algorithm, count in algorithm_counts.most_common():
    print(f"{algorithm}: {count}")


# Count the bitrate values
bitrate_counts = Counter()

for row in rows:
    bitrate = convert_to_number(
        row.get("selected_bitrate_kbps")
    )

    if bitrate is not None:
        bitrate_counts[bitrate] += 1

print("\nSELECTED BITRATES")
print("-" * 70)

for bitrate in sorted(bitrate_counts):
    count = bitrate_counts[bitrate]

    print(
        f"{bitrate:.3f} kbps: "
        f"{count} segments"
    )

print(
    f"\nDifferent bitrate levels: "
    f"{len(bitrate_counts)}"
)


# Count matched network operators
operator_counts = Counter()

for row in matched_rows:
    operator = row.get(
        "network_operator",
        "",
    ).strip()

    if operator != "":
        operator_counts[operator] += 1

print("\nNETWORK OPERATORS")
print("-" * 70)

for operator, count in operator_counts.most_common():
    print(f"{operator}: {count}")


# Show numerical information
print("\nNUMERICAL SUMMARY")
print("-" * 70)

show_numerical_summary(
    "Selected bitrate",
    [
        row.get("selected_bitrate_kbps")
        for row in rows
    ],
    "kbps",
)

print()

show_numerical_summary(
    "Estimated throughput",
    [
        row.get("estimated_throughput_kbps")
        for row in rows
    ],
    "kbps",
)

print()

show_numerical_summary(
    "Download duration",
    [
        row.get("download_duration_seconds")
        for row in rows
    ],
    "seconds",
)

print()

show_numerical_summary(
    "Network matching gap",
    [
        row.get("network_time_gap_seconds")
        for row in matched_rows
    ],
    "seconds",
)

print()

show_numerical_summary(
    "RSRP signal strength",
    [
        row.get("rsrp")
        for row in matched_rows
    ],
    "dBm",
)


# Check for possible data problems
duplicate_segments = 0
seen_segments = set()

invalid_durations = 0
large_network_gaps = 0

for row in rows:
    segment_identity = (
        row.get("experiment_key"),
        row.get("segment_number"),
    )

    if segment_identity in seen_segments:
        duplicate_segments += 1
    else:
        seen_segments.add(segment_identity)

    duration = convert_to_number(
        row.get("download_duration_seconds")
    )

    if duration is None or duration <= 0:
        invalid_durations += 1

for row in matched_rows:
    gap = convert_to_number(
        row.get("network_time_gap_seconds")
    )

    if gap is not None and gap > 15:
        large_network_gaps += 1


print("\nDATA QUALITY CHECKS")
print("-" * 70)

print(f"Duplicate segment rows: {duplicate_segments}")
print(f"Invalid download durations: {invalid_durations}")
print(f"Network gaps above 15 seconds: {large_network_gaps}")


print("\n" + "=" * 70)
print("INSPECTION COMPLETED")
print("=" * 70)