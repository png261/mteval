#!/usr/bin/env python3
"""
MTEval: Audit, Package & Upload Real PostgreSQL Benchmark to Zenodo.
"""

import os
import sys
import json
import tarfile
import hashlib
import time
import urllib.request
import urllib.error
from pathlib import Path

ZENODO_BUCKET = "https://zenodo.org/api/files/3a67ab95-fcb7-4c7e-917c-3e96767a673f"
ZENODO_TOKEN = "FZytxR3fQi5ufD1VZmt77BRhUM7tIJdz86TQoNSpDv63CGox0VCs58ZBQk89"

def compute_hashes(file_path: Path):
    h_sha = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h_sha.update(chunk)
    return h_sha.hexdigest()

def main():
    base_dir = Path(__file__).resolve().parent.parent
    subject_dir = base_dir / "mteval_dataset" / "subjects" / "postgres"
    dist_dir = base_dir / "dist" / "packages"
    dist_dir.mkdir(parents=True, exist_ok=True)
    tar_path = dist_dir / "postgres.tar.gz"
    catalog_path = base_dir / "mteval" / "data_loader" / "catalog.json"

    print("=" * 80)
    print("STEP 1: AUDITING POSTGRES DATASET QUALITY (14 CHECKS)")
    print("=" * 80)
    sys.path.insert(0, str(base_dir))
    from mteval.data_loader.quality import audit_dataset
    rep = audit_dataset(subject_dir, live_exec_test=True)
    print(f"[*] Audit Result: {rep.certified_level} ({rep.passed_checks}/{rep.total_checks} passed)")
    for r in rep.results:
        status_str = "PASS" if r.passed else "FAIL"
        print(f"    [{r.check_id}] {r.name}: {status_str} - {r.details}")

    if not rep.passed or rep.certified_level != "CERTIFIED_GOLD":
        print(f"[-] Quality gate failed! Level: {rep.certified_level}. Aborting packaging.")
        sys.exit(1)

    print("\n" + "=" * 80)
    print("STEP 2: PACKAGING ATOMIC ARCHIVE postgres.tar.gz")
    print("=" * 80)
    if tar_path.exists():
        tar_path.unlink()

    with tarfile.open(tar_path, "w:gz") as tar:
        for item in sorted(subject_dir.iterdir()):
            tar.add(item, arcname=f"subjects/postgres/{item.name}")
            print(f"    + Added: {item.name}")

    size_bytes = tar_path.stat().st_size
    sha256 = compute_hashes(tar_path)
    print(f"[*] Archive created: {tar_path.name}")
    print(f"    Size  : {size_bytes:,} bytes ({size_bytes / (1024*1024):.2f} MB)")
    print(f"    SHA256: {sha256}")

    print("\n" + "=" * 80)
    print("STEP 3: UPDATING CATALOG.JSON")
    print("=" * 80)
    with open(catalog_path, "r", encoding="utf-8") as f:
        catalog = json.load(f)

    # Read subject metadata
    with open(subject_dir / "subject_meta.json", "r", encoding="utf-8") as f:
        smeta = json.load(f)

    catalog["postgres"] = {
        "archive_name": "postgres.tar.gz",
        "byte_size": size_bytes,
        "sha256": sha256,
        "domain": smeta.get("domain", "Relational DBMS"),
        "version": smeta.get("version", "16.2"),
        "pairs_count": smeta.get("n_pairs", 1000),
        "mrs_count": smeta.get("n_mrs", 4),
        "mutants_count": smeta.get("n_mutants_total", 500),
        "real_defects_count": smeta.get("n_real_defects", 5),
        "certified_level": "CERTIFIED_GOLD"
    }

    with open(catalog_path, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2)
    print(f"[*] Catalog updated at {catalog_path}")

    print("\n" + "=" * 80)
    print("STEP 4: UPLOADING TO ZENODO (DEPOSITION 24424157)")
    print("=" * 80)
    upload_url = f"{ZENODO_BUCKET}/postgres.tar.gz"
    print(f"[*] Uploading to {upload_url}...")
    headers = {
        "Authorization": f"Bearer {ZENODO_TOKEN}"
    }

    req = urllib.request.Request(upload_url, headers=headers, method="PUT")
    with open(tar_path, "rb") as f:
        req.data = f.read()

    try:
        with urllib.request.urlopen(req) as resp:
            resp_data = json.loads(resp.read().decode())
            print(f"[+] Upload successful! Response: {resp_data.get('key')} ({resp_data.get('size')} bytes)")
            print(f"    Checksum: {resp_data.get('checksum')}")
    except urllib.error.HTTPError as e:
        print(f"[-] HTTP error during upload: {e.code} - {e.read().decode()}")
        sys.exit(1)

    print("\n" + "=" * 80)
    print("POSTGRES BENCHMARK OFFICIALLY DEPOSITED ON ZENODO")
    print("=" * 80)

if __name__ == "__main__":
    main()
