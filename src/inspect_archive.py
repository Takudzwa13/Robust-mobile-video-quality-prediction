import json
import tarfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

experiment_folders = [
    path for path in RAW_DATA_DIR.rglob("609986") if path.is_dir()
]

if not experiment_folders:
    raise FileNotFoundError("Experiment 609986 was not found.")

experiment_dir = experiment_folders[0]
archives = list(experiment_dir.glob("*.tar.gz"))

if not archives:
    raise FileNotFoundError("No TAR.GZ archive was found.")

print("=" * 60)
print("MONROE-AStream Archive Inspection")
print("=" * 60)

for archive_path in archives:
    print(f"\nArchive: {archive_path.name}")

    with tarfile.open(archive_path, "r:gz") as archive:
        members = [
            member for member in archive.getmembers()
            if member.isfile()
        ]

        print(f"Files inside archive: {len(members)}")

        for member in members:
            size_kb = member.size / 1024
            print(f"  {member.name} ({size_kb:.2f} KB)")

        print("\nJSON structures:")

        for member in members:
            if member.name.lower().endswith(".json"):
                extracted_file = archive.extractfile(member)

                if extracted_file is None:
                    continue

                try:
                    data = json.load(extracted_file)
                    print(f"\n  File: {member.name}")

                    if isinstance(data, dict):
                        print(f"  Top-level fields: {list(data.keys())}")
                    else:
                        print(f"  Data type: {type(data).__name__}")

                except (json.JSONDecodeError, UnicodeDecodeError) as error:
                    print(f"  Could not read {member.name}: {error}")

        print("\nCSV headers:")

        for member in members:
            if member.name.lower().endswith(".csv"):
                extracted_file = archive.extractfile(member)

                if extracted_file is None:
                    continue

                header = extracted_file.readline().decode(
                    "utf-8", errors="replace"
                ).strip()

                print(f"  {member.name}")
                print(f"  Header: {header}")

print("\nArchive inspection completed.")