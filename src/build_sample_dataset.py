import csv
import re
import tarfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

EXPERIMENT_ID = "609986"

experiment_dirs = [
    path for path in RAW_DATA_DIR.rglob(EXPERIMENT_ID)
    if path.is_dir()
]

if not experiment_dirs:
    raise FileNotFoundError(
        f"Experiment {EXPERIMENT_ID} was not found."
    )

experiment_dir = experiment_dirs[0]
archives = list(experiment_dir.glob("*.tar.gz"))

if not archives:
    raise FileNotFoundError("Experiment archive was not found.")

archive_path = archives[0]

network_path = (
    PROCESSED_DIR / "experiment_609986_network.csv"
)

if not network_path.exists():
    raise FileNotFoundError(
        "Run match_network_sample.py first."
    )

# Load the matched network measurements
network_rows = []

with network_path.open(
    "r", encoding="utf-8", newline=""
) as file:
    reader = csv.DictReader(file)

    for row in reader:
        row["timestamp"] = float(row["timestamp"])
        network_rows.append(row)

# Pattern for completed video-segment downloads
download_pattern = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2} "
    r"\d{2}:\d{2}:\d{2},\d{3}).*?"
    r"Downloaded (?P<url>https?://\S+)\. "
    r"Size = (?P<size>\d+) in "
    r"(?P<duration>[\d.eE+-]+) seconds"
)

segment_pattern = re.compile(
    r"bunny_2s(?P<number>\d+)\.m4s"
)

bitrate_pattern = re.compile(
    r"bunny_2s_(?P<bitrate>\d+)kbit"
)

combined_rows = []

with tarfile.open(archive_path, "r:gz") as archive:
    runtime_members = [
        member for member in archive.getmembers()
        if member.isfile()
        and "DASH_RUNTIME_LOG" in member.name
    ]

    if not runtime_members:
        raise FileNotFoundError(
            "Detailed DASH runtime log was not found."
        )

    extracted = archive.extractfile(runtime_members[0])

    if extracted is None:
        raise RuntimeError("Could not read runtime log.")

    runtime_text = extracted.read().decode(
        "utf-8", errors="replace"
    )

    for line in runtime_text.splitlines():
        match = download_pattern.search(line)

        if not match:
            continue

        url = match.group("url")
        filename = Path(urlparse(url).path).name

        segment_match = segment_pattern.search(filename)

        # Skip the initialization MP4 file
        if not segment_match:
            continue

        bitrate_match = bitrate_pattern.search(url)

        download_datetime = datetime.strptime(
            match.group("date"),
            "%Y-%m-%d %H:%M:%S,%f",
        ).replace(tzinfo=timezone.utc)

        download_timestamp = download_datetime.timestamp()
        segment_size = int(match.group("size"))
        download_duration = float(match.group("duration"))

        throughput_kbps = (
            segment_size * 8 / download_duration / 1000
            if download_duration > 0
            else None
        )

        nearest_network = min(
            network_rows,
            key=lambda row: abs(
                row["timestamp"] - download_timestamp
            ),
        )

        time_gap = abs(
            nearest_network["timestamp"] - download_timestamp
        )

        combined_rows.append(
            {
                "experiment_id": EXPERIMENT_ID,
                "segment_number": int(
                    segment_match.group("number")
                ),
                "segment_filename": filename,
                "download_datetime_utc":
                    download_datetime.isoformat(),
                "download_timestamp": download_timestamp,
                "selected_bitrate_kbps": (
                    int(bitrate_match.group("bitrate"))
                    if bitrate_match else None
                ),
                "segment_size_bytes": segment_size,
                "download_duration_seconds":
                    download_duration,
                "estimated_throughput_kbps":
                    throughput_kbps,
                "network_time_gap_seconds": time_gap,
                "operator": nearest_network["operator"],
                "band": nearest_network["band"],
                "frequency": nearest_network["frequency"],
                "cid": nearest_network["cid"],
                "rsrp": nearest_network["rsrp"],
                "rsrq": nearest_network["rsrq"],
                "rssi": nearest_network["rssi"],
            }
        )

combined_rows.sort(
    key=lambda row: row["segment_number"]
)

output_path = (
    PROCESSED_DIR
    / "experiment_609986_segment_network.csv"
)

if combined_rows:
    with output_path.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=combined_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(combined_rows)

print("=" * 70)
print("SAMPLE MULTIMODAL DATASET")
print("=" * 70)
print(f"Segments matched: {len(combined_rows)}")
print(f"Output: {output_path}")

print("\nFirst five combined rows:")

for row in combined_rows[:5]:
    print(row)

if combined_rows:
    largest_gap = max(
        row["network_time_gap_seconds"]
        for row in combined_rows
    )
    print(
        "\nLargest network matching gap: "
        f"{largest_gap:.2f} seconds"
    )

print("\nSample dataset creation completed.")