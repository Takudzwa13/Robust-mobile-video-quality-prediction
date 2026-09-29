from pathlib import Path
from collections import Counter
import json

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

summary_files = [
    file
    for file in RAW_DATA_DIR.rglob("*_summary.json")
    if "MONROE-AStream" in str(file)
]

print("=" * 70)
print("MONROE-ASTREAM EXPERIMENT INVENTORY")
print("=" * 70)

print(f"\nSummary files found: {len(summary_files)}")

videos = Counter()
algorithms = Counter()
operators = Counter()
nodes = Counter()
interfaces = Counter()

failed_files = []

for summary_file in summary_files:
    try:
        with open(summary_file, "r", encoding="utf-8") as file:
            record = json.load(file)

        videos[str(record.get("cnf_astream_video", "Unknown"))] += 1
        algorithms[str(record.get("cnf_astream_playback", "Unknown"))] += 1
        operators[str(record.get("Operator", "Unknown"))] += 1
        nodes[str(record.get("NodeId", "Unknown"))] += 1
        interfaces[str(record.get("Interface", "Unknown"))] += 1

    except Exception as error:
        failed_files.append((summary_file, str(error)))

print("\nVIDEOS")
print("-" * 70)
for name, count in videos.most_common():
    print(f"{name}: {count}")

print("\nSTREAMING ALGORITHMS")
print("-" * 70)
for name, count in algorithms.most_common():
    print(f"{name}: {count}")

print("\nOPERATORS")
print("-" * 70)
for name, count in operators.most_common():
    print(f"{name}: {count}")

print("\nNODES")
print("-" * 70)
for name, count in nodes.most_common():
    print(f"Node {name}: {count}")

print("\nINTERFACES")
print("-" * 70)
for name, count in interfaces.most_common():
    print(f"{name}: {count}")

print(f"\nFiles that could not be read: {len(failed_files)}")
print("\nInventory completed.")