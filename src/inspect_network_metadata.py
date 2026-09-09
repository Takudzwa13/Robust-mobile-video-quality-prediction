import csv
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

metadata_files = list(
    RAW_DATA_DIR.rglob("monroe-metadata-device-modem.csv")
)

if not metadata_files:
    raise FileNotFoundError(
        "monroe-metadata-device-modem.csv was not found."
    )

metadata_path = metadata_files[0]

print("=" * 70)
print("NETWORK METADATA INSPECTION")
print("=" * 70)
print(f"File: {metadata_path}")
print(f"Size: {metadata_path.stat().st_size / (1024 * 1024):.2f} MB")

with metadata_path.open(
    "r", encoding="utf-8", errors="replace", newline=""
) as file:
    reader = csv.DictReader(file)

    print("\nColumns:")
    for column in reader.fieldnames or []:
        print(f"  {column}")

    print("\nFirst three rows:")
    for row_number, row in enumerate(reader, start=1):
        print(f"\nRow {row_number}:")
        for key, value in row.items():
            print(f"  {key}: {value}")

        if row_number == 3:
            break

print("\nMetadata inspection completed.")