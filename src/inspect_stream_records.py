import csv
import io
import tarfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

experiment_dirs = [
    path for path in RAW_DATA_DIR.rglob("609986") if path.is_dir()
]

if not experiment_dirs:
    raise FileNotFoundError("Experiment 609986 was not found.")

experiment_dir = experiment_dirs[0]
archives = list(experiment_dir.glob("*.tar.gz"))

if not archives:
    raise FileNotFoundError("No TAR.GZ archive was found.")

archive_path = archives[0]

print("=" * 70)
print("STREAMING RECORD INSPECTION")
print("=" * 70)
print(f"Archive: {archive_path.name}")

with tarfile.open(archive_path, "r:gz") as archive:
    members = [
        member for member in archive.getmembers()
        if member.isfile()
    ]

    # Inspect the buffer CSV
    buffer_members = [
        member for member in members
        if "BUFFER_LOG" in member.name and member.name.endswith(".csv")
    ]

    for member in buffer_members:
        extracted = archive.extractfile(member)

        if extracted is None:
            continue

        text = extracted.read().decode("utf-8", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)

        print("\nBUFFER CSV")
        print("-" * 70)
        print(f"File: {member.name}")
        print(f"Columns: {reader.fieldnames}")
        print(f"Number of rows: {len(rows)}")
        print("\nFirst five rows:")

        for row in rows[:5]:
            print(row)

    # Inspect useful lines from the detailed runtime log
    runtime_members = [
        member for member in members
        if "DASH_RUNTIME_LOG" in member.name
    ]

    keywords = [
        "segment",
        "download",
        "bitrate",
        "buffer",
        ".m4s",
    ]

    for member in runtime_members:
        extracted = archive.extractfile(member)

        if extracted is None:
            continue

        text = extracted.read().decode("utf-8", errors="replace")
        lines = text.splitlines()

        useful_lines = [
            line for line in lines
            if any(keyword in line.lower() for keyword in keywords)
        ]

        print("\nRUNTIME LOG")
        print("-" * 70)
        print(f"File: {member.name}")
        print(f"Total lines: {len(lines)}")
        print(f"Useful matching lines: {len(useful_lines)}")
        print("\nFirst 30 matching lines:")

        for line in useful_lines[:30]:
            print(line)

print("\nInspection completed.")