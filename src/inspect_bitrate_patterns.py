import json
import tarfile
from pathlib import Path


# Find the main project folder
project_folder = Path(__file__).resolve().parents[1]

# Location of the raw dataset
raw_data_folder = project_folder / "data" / "raw"

# The three streaming algorithms we want to inspect
wanted_algorithms = ["basic", "sara", "netflix"]

# Keep track of algorithms already inspected
completed_algorithms = []


print("=" * 60)
print("BITRATE INSPECTION")
print("=" * 60)


# Find all experiment summary files
summary_files = list(
    raw_data_folder.rglob("*_summary.json")
)

print("Summary files found:", len(summary_files))


# Check each summary file
for summary_file in summary_files:

    # Stop when all three algorithms are completed
    if len(completed_algorithms) == 3:
        break

    try:
        with open(
            summary_file,
            "r",
            encoding="utf-8"
        ) as file:
            summary_data = json.load(file)

    except Exception:
        continue

    # Read the streaming algorithm
    algorithm = summary_data.get(
        "cnf_astream_playback",
        ""
    )

    algorithm = str(algorithm).lower().strip()

    # Skip algorithms that we do not need
    if algorithm not in wanted_algorithms:
        continue

    # Skip an algorithm already inspected
    if algorithm in completed_algorithms:
        continue

    # Find the archive in the same experiment folder
    archive_files = list(
        summary_file.parent.glob("*.tar.gz")
    )

    if len(archive_files) == 0:
        continue

    archive_file = archive_files[0]

    print("\n" + "=" * 60)
    print("ALGORITHM:", algorithm.upper())
    print("=" * 60)

    print("Node:", summary_data.get("NodeId"))
    print("Time:", summary_data.get("Time"))
    print("Archive:", archive_file.name)

    try:
        archive = tarfile.open(
            archive_file,
            "r:gz"
        )

    except Exception as error:
        print("Could not open archive:", error)
        continue

    # Look for the detailed runtime log
    runtime_log = None

    for member in archive.getmembers():

        if (
            member.isfile()
            and "DASH_RUNTIME_LOG" in member.name
        ):
            runtime_log = member
            break

    if runtime_log is None:
        print("Runtime log was not found.")
        archive.close()
        continue

    extracted_file = archive.extractfile(
        runtime_log
    )

    if extracted_file is None:
        print("Runtime log could not be opened.")
        archive.close()
        continue

    log_text = extracted_file.read().decode(
        "utf-8",
        errors="replace"
    )

    print("\nBitrate-related lines:")
    print("-" * 60)

    lines_printed = 0

    for line in log_text.splitlines():

        small_line = line.lower()

        # Print lines that may contain bitrate information
        if (
            "selected" in small_line
            or "next_bitrate" in small_line
            or "representation" in small_line
            or "segment url" in small_line
        ):
            print(line.strip())

            lines_printed = lines_printed + 1

        # Print only the first 20 useful lines
        if lines_printed == 20:
            break

    if lines_printed == 0:
        print("No bitrate-related lines were found.")

    archive.close()

    completed_algorithms.append(algorithm)


print("\n" + "=" * 60)
print("INSPECTION FINISHED")
print("=" * 60)

print(
    "Algorithms inspected:",
    completed_algorithms
)