#!/usr/bin/env python3
"""Write a MiSTer Downloader custom database (db.json.zip).

Usage:
  make_db.py --db-id OWNER/REPO --out db.json.zip \
      --file SD_PATH LOCAL_FILE URL [--file ...]

SD_PATH is relative to /media/fat, e.g. _Computer/C64_drivesounds_20261129.rbf
Format: https://github.com/MiSTer-devel/Downloader_MiSTer/blob/main/docs/custom-databases.md
"""
import argparse
import hashlib
import json
import os
import time
import zipfile

ap = argparse.ArgumentParser()
ap.add_argument("--db-id", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--file", nargs=3, action="append", required=True,
                metavar=("SD_PATH", "LOCAL_FILE", "URL"))
args = ap.parse_args()

files, folders = {}, {}
for sd_path, local, url in args.file:
    if sd_path.startswith("/") or ".." in sd_path.split("/"):
        raise SystemExit(f"invalid path: {sd_path}")
    data = open(local, "rb").read()
    files[sd_path] = {"hash": hashlib.md5(data).hexdigest(), "size": len(data), "url": url}
    parts = sd_path.split("/")[:-1]
    for i in range(1, len(parts) + 1):
        folders["/".join(parts[:i]) + "/"] = {}

db = {"v": 1, "db_id": args.db_id, "timestamp": int(time.time()),
      "files": files, "folders": folders}

with zipfile.ZipFile(args.out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("db.json", json.dumps(db, indent=2))
print(json.dumps(db, indent=2))
print(f"wrote {args.out} ({os.path.getsize(args.out)} bytes)")
