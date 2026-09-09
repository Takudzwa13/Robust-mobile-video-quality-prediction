import json
from pathlib import Path


# Locate the project and raw-data folders
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

# Find sample experiment 609986
experiment_folders = [
    path for path in RAW_DATA_DIR.rglob("609986") if path.is_dir()
]

if not experiment_folders:
    raise FileNotFoundError(
        "Experiment 609986 was not found inside data/raw."
    )

experiment_dir = experiment_folders[0]

print("=" * 60)
print("MONROE-AStream Dataset Inspection")
print("=" * 60)
print(f"Experiment folder: {experiment_dir}")
print("\nFiles found:")

# Display every file inside the experiment
files = [path for path in experiment_dir.rglob("*") if path.is_file()]

for file_path in sorted(files):
    relative_path = file_path.relative_to(experiment_dir)
    size_kb = file_path.stat().st_size / 1024
    print(f"  {relative_path} ({size_kb:.2f} KB)")

print(f"\nTotal files: {len(files)}")

# Find and inspect JSON files
json_files = [
    path for path in files if path.suffix.lower() == ".json"
]

print(f"JSON files found: {len(json_files)}")

for json_file in json_files:
    print("\n" + "-" * 60)
    print(f"JSON file: {json_file.name}")

    try:
        with json_file.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, dict):
            print("Fields:")
            for key, value in data.items():
                print(f"  {key}: {value}")
        else:
            print(f"JSON data type: {type(data).__name__}")

    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        print(f"Could not read JSON: {error}")

print("\nInspection completed.")