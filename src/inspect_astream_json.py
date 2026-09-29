import json
import tarfile
from pathlib import Path
from pprint import pprint


# Main project folders
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

# The algorithms we want to inspect
algorithms_needed = ["basic", "netflix", "sara"]


def find_summary_files():
    """Find all experiment summary JSON files."""
    summary_files = []

    for file_path in RAW_DATA_DIR.rglob("*_summary.json"):
        summary_files.append(file_path)

    return summary_files


def find_archive(summary_path):
    """Find the archive stored beside a summary file."""
    archives = []

    for file_path in summary_path.parent.glob("*.tar.gz"):
        archives.append(file_path)

    if len(archives) == 0:
        return None

    return archives[0]


def read_experiment_summary(summary_path):
    """Read basic information from an experiment summary."""
    with summary_path.open("r", encoding="utf-8") as file:
        information = json.load(file)

    algorithm = str(
        information.get("cnf_astream_playback", "")
    ).lower()

    return algorithm, information


def inspect_astream_json(archive_path):
    """Display the AStream JSON stored inside an archive."""
    with tarfile.open(archive_path, "r:gz") as archive:
        ast_json_members = []

        for member in archive.getmembers():
            filename = Path(member.name).name

            if (
                member.isfile()
                and filename.startswith("ASTREAM_")
                and filename.endswith(".json")
            ):
                ast_json_members.append(member)

        if len(ast_json_members) == 0:
            print("No ASTREAM JSON file was found.")
            return

        member = ast_json_members[0]
        extracted_file = archive.extractfile(member)

        if extracted_file is None:
            print("The ASTREAM JSON file could not be opened.")
            return

        text = extracted_file.read().decode(
            "utf-8",
            errors="replace"
        )

        data = json.loads(text)

        print(f"JSON file: {member.name}")
        print(f"Top-level fields: {list(data.keys())}")

        print("\nPLAYBACK TYPE")
        print("-" * 70)
        pprint(data.get("playback_type"))

        print("\nVIDEO METADATA")
        print("-" * 70)
        pprint(data.get("video_metadata"))

        print("\nSEGMENT INFORMATION")
        print("-" * 70)

        segment_info = data.get("segment_info")

        print(f"Python type: {type(segment_info).__name__}")

        if isinstance(segment_info, list):
            print(f"Number of records: {len(segment_info)}")
            print("\nFirst five records:")

            for record in segment_info[:5]:
                pprint(record)
                print()

        elif isinstance(segment_info, dict):
            print(f"Fields: {list(segment_info.keys())}")
            print("\nFirst part of the segment information:")

            items_shown = 0

            for key, value in segment_info.items():
                print(f"\n{key}:")
                pprint(value)

                items_shown += 1

                if items_shown == 5:
                    break

        else:
            pprint(segment_info)

        print("\nPLAYBACK INFORMATION")
        print("-" * 70)

        playback_info = data.get("playback_info")

        print(f"Python type: {type(playback_info).__name__}")

        if isinstance(playback_info, list):
            print(f"Number of records: {len(playback_info)}")
            print("\nFirst five records:")

            for record in playback_info[:5]:
                pprint(record)
                print()

        elif isinstance(playback_info, dict):
            print(f"Fields: {list(playback_info.keys())}")

            items_shown = 0

            for key, value in playback_info.items():
                print(f"\n{key}:")
                pprint(value)

                items_shown += 1

                if items_shown == 5:
                    break

        else:
            pprint(playback_info)


print("=" * 70)
print("ASTREAM JSON INSPECTION")
print("=" * 70)

summary_files = find_summary_files()

print(f"Summary files found: {len(summary_files)}")

inspected_algorithms = []

for required_algorithm in algorithms_needed:
    matching_summary = None
    summary_information = None

    for summary_path in summary_files:
        try:
            algorithm, information = read_experiment_summary(
                summary_path
            )
        except (OSError, json.JSONDecodeError):
            continue

        if algorithm == required_algorithm:
            matching_summary = summary_path
            summary_information = information
            break

    print("\n" + "=" * 70)
    print(f"ALGORITHM: {required_algorithm.upper()}")
    print("=" * 70)

    if matching_summary is None:
        print("No experiment was found.")
        continue

    archive_path = find_archive(matching_summary)

    if archive_path is None:
        print("No archive was found.")
        continue

    print(f"Node: {summary_information.get('NodeId')}")
    print(f"Time: {summary_information.get('Time')}")
    print(f"Archive: {archive_path.name}")
    print()

    try:
        inspect_astream_json(archive_path)
        inspected_algorithms.append(required_algorithm)

    except (OSError, tarfile.TarError, json.JSONDecodeError) as error:
        print(f"Could not inspect this experiment: {error}")

print("\n" + "=" * 70)
print("INSPECTION FINISHED")
print("=" * 70)

print("Algorithms inspected:")

for algorithm in inspected_algorithms:
    print(f"- {algorithm}")