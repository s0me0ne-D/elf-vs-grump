"""Download the Poly Haven (CC0) scans listed in assets.tsv and verify them.

Usage: python fetch_assets.py [folder]     (default: ~/ext/ph, or $POLYHAVEN)
"""
import csv
import hashlib
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
target = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("POLYHAVEN", os.path.expanduser("~/ext/ph"))


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


with open(os.path.join(HERE, "assets.tsv"), newline="") as f:
    rows = list(csv.DictReader(f, delimiter="\t"))

for i, row in enumerate(rows, 1):
    path = os.path.join(target, row["path"])
    if os.path.exists(path) and digest(path) == row["sha256"]:
        continue
    os.makedirs(os.path.dirname(path), exist_ok=True)
    print(f"{i}/{len(rows)} {row['path']}")
    request = urllib.request.Request(row["url"], headers={"User-Agent": "asset-fetch/1.0"})
    with urllib.request.urlopen(request) as response, open(path + ".part", "wb") as out:
        out.write(response.read())
    if digest(path + ".part") != row["sha256"]:
        sys.exit(f"checksum mismatch: {row['path']}")
    os.replace(path + ".part", path)
print("all", len(rows), "files are in", target)
