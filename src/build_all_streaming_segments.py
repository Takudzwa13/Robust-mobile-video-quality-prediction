import csv
import json
import re
import tarfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse


# Project folders
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "all_streaming_segments.csv"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# Finds completed downloads in the runtime log
download_pattern = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2} "
    r"\d{2}:\d{2}:\d{2},\d{3}).*?"
    r"Downloaded (?P<url>https?://\S+?)\.\s+"
    r"Size = (?P<size>\d+) in "
    r"(?P<duration>[\d.eE+-]+) seconds"
)

# Gets the segment number from the filename
segment_pattern = re.compile(
    r"bunny_2s(?P<number>\d+)\.m4s",
    re.IGNORECASE,
)


def load_summary(summary_file):
    """Read one experiment summary."""

    with summary_file.open(
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def find_archive(summary_file):
    """Find the archive for an experiment."""

    archive_name = summary_file.name.replace(
        "_summary.json",
        ".extra.tar.gz",
    )

    archive_file = summary_file.parent / archive_name

    if archive_file.exists():
        return archive_file

    archives = list(
        summary_file.parent.glob("*.tar.gz")
    )

    if len(archives) > 0:
        return archives[0]

    return None


def load_segment_information(archive):
    """Read segment details from the ASTREAM JSON."""

    segments = {}
    json_member = None

    for member in archive.getmembers():
        filename = Path(member.name).name

        if (
            member.isfile()
            and filename.startswith("ASTREAM_")
            and filename.endswith(".json")
        ):
            json_member = member
            break

    if json_member is None:
        return segments

    extracted_file = archive.extractfile(json_member)

    if extracted_file is None:
        return segments

    text = extracted_file.read().decode(
        "utf-8",
        errors="replace",
    )

    data = json.loads(text)
    segment_info = data.get("segment_info", [])

    for record in segment_info:
        if not isinstance(record, list):
            continue

        if len(record) < 4:
            continue

        filename = str(record[0])
        number_match = segment_pattern.search(filename)

        # Ignore the starting MP4 file
        if number_match is None:
            continue

        try:
            bitrate_bps = float(record[1])
            size_bytes = int(record[2])
            duration_seconds = float(record[3])

        except (TypeError, ValueError):
            continue

        segments[filename] = {
            "segment_number": int(
                number_match.group("number")
            ),
            "bitrate_bps": bitrate_bps,
            "size_bytes": size_bytes,
            "duration_seconds": duration_seconds,
        }

    return segments


def load_download_times(archive):
    """Read download times from the runtime log."""

    downloads = {}
    runtime_member = None

    for member in archive.getmembers():
        if (
            member.isfile()
            and "DASH_RUNTIME_LOG" in member.name
        ):
            runtime_member = member
            break

    if runtime_member is None:
        return downloads

    extracted_file = archive.extractfile(runtime_member)

    if extracted_file is None:
        return downloads

    text = extracted_file.read().decode(
        "utf-8",
        errors="replace",
    )

    for line in text.splitlines():
        match = download_pattern.search(line)

        if match is None:
            continue

        url = match.group("url")
        filename = Path(urlparse(url).path).name

        # Only keep numbered video segments
        if segment_pattern.search(filename) is None:
            continue

        try:
            download_time = datetime.strptime(
                match.group("date"),
                "%Y-%m-%d %H:%M:%S,%f",
            )

            download_time = download_time.replace(
                tzinfo=timezone.utc
            )

        except ValueError:
            continue

        downloads[filename] = {
            "datetime_utc": download_time.isoformat(),
            "timestamp": download_time.timestamp(),
        }

    return downloads


def process_experiment(summary_file):
    """Create rows for one experiment."""

    rows = []

    summary = load_summary(summary_file)

    algorithm = str(
        summary.get(
            "cnf_astream_playback",
            "unknown",
        )
    ).lower()

    node_id = summary.get("NodeId")
    interface = summary.get("Interface")
    operator = summary.get("Operator")
    experiment_time = summary.get("Time")

    experiment_id = summary_file.parent.name

    # This gives every experiment a unique name
    experiment_key = (
        f"{algorithm}_"
        f"{node_id}_"
        f"{interface}_"
        f"{experiment_time}"
    )

    archive_file = find_archive(summary_file)

    if archive_file is None:
        return rows, "missing_archive"

    with tarfile.open(
        archive_file,
        "r:gz",
    ) as archive:

        segments = load_segment_information(archive)
        downloads = load_download_times(archive)

    if len(segments) == 0:
        return rows, "missing_json"

    if len(downloads) == 0:
        return rows, "missing_log"

    for filename in segments:
        if filename not in downloads:
            continue

        segment = segments[filename]
        download = downloads[filename]

        bitrate_bps = segment["bitrate_bps"]
        bitrate_kbps = bitrate_bps / 1000

        size_bytes = segment["size_bytes"]
        duration_seconds = segment["duration_seconds"]

        if duration_seconds > 0:
            throughput_kbps = (
                size_bytes
                * 8
                / duration_seconds
                / 1000
            )
        else:
            throughput_kbps = None

        row = {
            "experiment_key": experiment_key,
            "experiment_id": experiment_id,
            "algorithm": algorithm,
            "nodeid": node_id,
            "interface": interface,
            "operator": operator,
            "experiment_time": experiment_time,
            "segment_number":
                segment["segment_number"],
            "segment_filename": filename,
            "download_datetime_utc":
                download["datetime_utc"],
            "download_timestamp":
                download["timestamp"],
            "selected_bitrate_bps":
                bitrate_bps,
            "selected_bitrate_kbps":
                round(bitrate_kbps, 3),
            "segment_size_bytes":
                size_bytes,
            "download_duration_seconds":
                duration_seconds,
            "estimated_throughput_kbps":
                throughput_kbps,
        }

        rows.append(row)

    rows.sort(
        key=lambda row: row["segment_number"]
    )

    return rows, "success"


print("=" * 70)
print("BUILDING CORRECTED STREAMING DATASET")
print("=" * 70)

summary_files = list(
    RAW_DATA_DIR.rglob("*_summary.json")
)

summary_files.sort()

print(f"Experiments found: {len(summary_files)}")
print()


all_rows = []

successful = 0
missing_archives = 0
missing_json_files = 0
missing_logs = 0
failed = 0


for number, summary_file in enumerate(
    summary_files,
    start=1,
):
    try:
        rows, result = process_experiment(summary_file)

        if result == "success":
            successful += 1
            all_rows.extend(rows)

        elif result == "missing_archive":
            missing_archives += 1

        elif result == "missing_json":
            missing_json_files += 1

        elif result == "missing_log":
            missing_logs += 1

    except (
        OSError,
        ValueError,
        json.JSONDecodeError,
        tarfile.TarError,
    ) as error:

        failed += 1

        print(
            f"Problem with "
            f"{summary_file.parent.name}: {error}"
        )

    if number % 25 == 0:
        print(
            f"Processed {number} of "
            f"{len(summary_files)} experiments"
        )


# Put the rows in a clear order
all_rows.sort(
    key=lambda row: (
        row["experiment_key"],
        row["segment_number"],
    )
)


# Save the dataset
if len(all_rows) > 0:
    column_names = [
        "experiment_key",
        "experiment_id",
        "algorithm",
        "nodeid",
        "interface",
        "operator",
        "experiment_time",
        "segment_number",
        "segment_filename",
        "download_datetime_utc",
        "download_timestamp",
        "selected_bitrate_bps",
        "selected_bitrate_kbps",
        "segment_size_bytes",
        "download_duration_seconds",
        "estimated_throughput_kbps",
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
        writer.writerows(all_rows)


# Check the final results
experiment_keys = set()
bitrate_values = set()

for row in all_rows:
    experiment_keys.add(row["experiment_key"])
    bitrate_values.add(
        row["selected_bitrate_kbps"]
    )


print()
print("=" * 70)
print("RESULTS")
print("=" * 70)

print(f"Successful experiments: {successful}")
print(f"Unique experiments: {len(experiment_keys)}")
print(f"Total segments: {len(all_rows)}")
print(f"Different bitrates: {len(bitrate_values)}")
print(f"Missing archives: {missing_archives}")
print(f"Missing ASTREAM JSON files: {missing_json_files}")
print(f"Missing runtime logs: {missing_logs}")
print(f"Failed experiments: {failed}")
print(f"Output file: {OUTPUT_FILE}")

print("\nFirst ten bitrate values:")

for bitrate in sorted(bitrate_values)[:10]:
    print(f"  {bitrate} kbps")

print("\nCorrected dataset creation completed.")
