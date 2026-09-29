import json
import tarfile
from pathlib import Path


# Find the main project folder
project_folder = Path(__file__).resolve().parents[1]

# Location of the raw dataset
raw_data_folder = project_folder / "data" / "raw"

# Streaming algorithms that we want to inspect
wanted_algorithms = ["basic", "sara", "netflix"]

# This list remembers the algorithms already inspected
completed_algorithms = []


print("=" * 70)
print("SELECTED BITRATE INSPECTION")
print("=" * 70)


# Find all experiment summary files
summary_files = list(
    raw_data_folder.rglob("*_summary.json")
)

print("Summary files found:", len(summary_files))


# Check the summary files one at a time
for summary_file in summary_files:

    # Stop after finding all three algorithms
    if len(completed_algorithms) == 3:
        break

    # Open the summary JSON file
    try:
        with summary_file.open(
            "r",
            encoding="utf-8"
        ) as file:
            summary_data = json.load(file)

    except Exception:
        continue

    # Get the name of the streaming algorithm
    algorithm = summary_data.get(
        "cnf_astream_playback",
        ""
    )

    algorithm = str(algorithm).lower().strip()

    # Ignore algorithms that we do not need
    if algorithm not in wanted_algorithms:
        continue

    # Ignore an algorithm already inspected
    if algorithm in completed_algorithms:
        continue

    # Find the archive in the experiment folder
    archive_files = list(
        summary_file.parent.glob("*.tar.gz")
    )

    if len(archive_files) == 0:
        continue

    archive_file = archive_files[0]

    print("\n" + "=" * 70)
    print("ALGORITHM:", algorithm.upper())
    print("=" * 70)

    print("Node:", summary_data.get("NodeId"))
    print("Time:", summary_data.get("Time"))
    print("Archive:", archive_file.name)

    # Open the archive
    try:
        archive = tarfile.open(
            archive_file,
            "r:gz"
        )

    except Exception as error:
        print("Could not open the archive.")
        print("Error:", error)
        continue

    # Find the detailed DASH runtime log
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

    # Open the runtime log
    extracted_file = archive.extractfile(
        runtime_log
    )

    if extracted_file is None:
        print("Runtime log could not be opened.")
        archive.close()
        continue

    # Read the runtime log as text
    log_text = extracted_file.read().decode(
        "utf-8",
        errors="replace"
    )

    print("\nUseful bitrate lines:")
    print("-" * 70)

    lines_printed = 0

    # Check every line in the runtime log
    for line in log_text.splitlines():

        small_line = line.lower()

        # Ignore URL lines because they normally show 50kbit
        if "segment url" in small_line:
            continue

        # Ignore the line that only gives the number
        # of available representations
        if "media has" in small_line:
            continue

        # Find lines that may show the selected bitrate
        useful_line = False

        if "selected" in small_line:
            useful_line = True

        elif "next_bitrate" in small_line:
            useful_line = True

        elif "started playing with representation" in small_line:
            useful_line = True

        elif "switching" in small_line:
            useful_line = True

        elif "new bitrate" in small_line:
            useful_line = True

        elif "bitrate =" in small_line:
            useful_line = True

        # Print the useful line
        if useful_line:
            print(line.strip())
            lines_printed = lines_printed + 1

        # Stop after printing 40 useful lines
        if lines_printed >= 40:
            break

    if lines_printed == 0:
        print("No selected-bitrate lines were found.")

    # Close the archive
    archive.close()

    # Mark this algorithm as completed
    completed_algorithms.append(algorithm)


print("\n" + "=" * 70)
print("INSPECTION FINISHED")
print("=" * 70)

print("Algorithms inspected:")

for algorithm in completed_algorithms:
    print("-", algorithm)