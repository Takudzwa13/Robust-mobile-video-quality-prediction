import json
import tarfile
from pathlib import Path

# Find this exact experiment
archive_name = (
    "*basic_234_op0_20180220-193204.extra.tar.gz"
)

archives = list(
    Path("data/raw").rglob(archive_name)
)

if len(archives) != 1:
    raise ValueError("Expected one experiment archive.")

# Read the original JSON inside the archive
with tarfile.open(archives[0], "r:gz") as archive:

    json_files = []

    for member in archive.getmembers():
        filename = Path(member.name).name

        if filename.startswith("ASTREAM_"):
            if filename.endswith(".json"):
                json_files.append(member)

    if len(json_files) != 1:
        raise ValueError("Expected one ASTREAM JSON file.")

    file = archive.extractfile(json_files[0])
    records = json.load(file)

# Show the original segment bitrate values
print("ORIGINAL JSON BITRATES")

count = 0

for segment in records["segment_info"]:

    filename = segment[0]
    bitrate = float(segment[1]) / 1000

    if filename.endswith(".m4s"):
        print(filename, ":", bitrate, "kbps")

        count += 1

        if count == 16:
            break