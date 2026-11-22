#!/usr/bin/env python3
import sys
import time
import hashlib
import subprocess
import urllib.request
import json
from pathlib import Path

BUCKET_URL = "https://zenodo.org/api/files/3a67ab95-fcb7-4c7e-917c-3e96767a673f"
TOKEN = "FZytxR3fQi5ufD1VZmt77BRhUM7tIJdz86TQoNSpDv63CGox0VCs58ZBQk89"
PACKAGES_DIR = Path("/home/png/mteval/dist/packages")

SUBJECTS = [
    "tcas",
    "replace",
    "schedule",
    "schedule2",
    "totinfo",
    "print_tokens2",
    "grep",
    "tvm",
    "duckdb",
    "cvc4",
    "postgres",
    "z3",
    "sqlite"
]

def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def get_zenodo_files():
    req = urllib.request.Request(
        "https://zenodo.org/api/deposit/depositions/24424157",
        headers={"Authorization": f"Bearer {TOKEN}"}
    )
    try:
        with urllib.request.urlopen(req) as resp:
            dep = json.load(resp)
        return {f["filename"]: f for f in dep.get("files", [])}
    except Exception as e:
        print(f"[!] Failed to query Zenodo metadata: {e}")
        return {}

def upload_file(filename: str, zenodo_files: dict):
    filepath = PACKAGES_DIR / filename
    if not filepath.exists():
        print(f"[!] {filename} NOT FOUND, skipping.", flush=True)
        return False

    size_mb = filepath.stat().st_size / (1024 * 1024)
    loc_md5 = md5_file(filepath)
    
    # Check if Zenodo already has this exact file
    zf = zenodo_files.get(filename)
    if zf and zf.get("checksum") == loc_md5 and zf.get("filesize") == filepath.stat().st_size:
        print(f"[✓] {filename} ({size_mb:.2f} MB) ALREADY IN ZENODO with identical MD5 ({loc_md5})! Skipping upload.", flush=True)
        return True

    print(f"[*] Uploading {filename} ({size_mb:.2f} MB, MD5: {loc_md5})...", flush=True)

    url = f"{BUCKET_URL}/{filename}"
    cmd = [
        "curl", "-s", "-S", "--fail",
        "-X", "PUT",
        "-H", f"Authorization: Bearer {TOKEN}",
        "--upload-file", str(filepath),
        url
    ]

    t0 = time.time()
    res = subprocess.run(cmd, capture_output=True, text=True)
    elapsed = time.time() - t0

    if res.returncode == 0:
        speed = size_mb / elapsed if elapsed > 0 else 0
        print(f"[✓] {filename} UPLOADED SUCCESSFULLY in {elapsed:.1f}s ({speed:.2f} MB/s)!", flush=True)
        return True
    else:
        print(f"[✗] {filename} FAILED (exit code {res.returncode}): {res.stderr[:200]}", flush=True)
        return False

def main():
    print("=== STARTING ZENODO 100% EMPIRICAL DATASET DEPOSITION ===", flush=True)
    print(f"Target Bucket: {BUCKET_URL}", flush=True)
    z_files = get_zenodo_files()
    total_uploaded = 0
    for subj in SUBJECTS:
        fname = f"{subj}.tar.gz"
        if upload_file(fname, z_files):
            total_uploaded += 1
    print(f"\n=== UPLOADED/VERIFIED {total_uploaded}/{len(SUBJECTS)} PACKAGES ON ZENODO ===", flush=True)

if __name__ == "__main__":
    main()
