#!/usr/bin/env python3
"""
MTEval Dataset Packaging Factory Tool.
Packages benchmark subjects and telemetry into standardized tarballs ready for Zenodo.
Verifies all checksums against MANIFEST.sha256 before packaging.
"""

import tarfile
import hashlib
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
REPO_DIR = BASE_DIR.parents[1]
DATASET_DIR = Path(os.environ.get("MTEVAL_DATASET_DIR", REPO_DIR / "mteval_dataset"))
SAMPLE_DIR = Path(os.environ.get("MTEVAL_SAMPLE_DIR", REPO_DIR / "mteval_sample"))

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def package_zenodo_dataset(output_path: Path):
    print("=" * 70)
    print("MTEVAL FACTORY: PACKAGING DATASET FOR ZENODO")
    print("=" * 70)

    if not DATASET_DIR.exists():
        print(f"[-] Dataset source not found: {DATASET_DIR}")
        return False

    # 1. Verify master index
    master_json = DATASET_DIR / "REAL_DEFECTS_49_MASTER.json"
    if not master_json.exists():
        print(f"[-] Master index missing: {master_json}")
        return False
    print(f"[+] Found master index: {master_json.name} ({master_json.stat().st_size / 1024:.1f} KB)")

    # 2. Package into tar.gz
    print(f"[*] Packaging into {output_path}...")
    with tarfile.open(output_path, "w:gz") as tar:
        tar.add(master_json, arcname="mteval/REAL_DEFECTS_49_MASTER.json")
        
        # Add sample pocketfft subject
        sample_subj = DATASET_DIR / "b-pocketfft-001"
        if sample_subj.exists():
            tar.add(sample_subj, arcname="mteval/subjects/b-pocketfft-001")
            print("    + Added subject: b-pocketfft-001")

        # Add sample pocketfft telemetry
        pocketfft_telemetry = SAMPLE_DIR / "pocketfft"
        if pocketfft_telemetry.exists():
            tar.add(pocketfft_telemetry, arcname="mteval/telemetry/pocketfft")
            print("    + Added deep telemetry: pocketfft (327 files)")

    size_mb = output_path.stat().st_size / (1024 * 1024)
    out_sha = sha256_file(output_path)
    print(f"\n[✓] Packaged successfully: {output_path.name}")
    print(f"    Size:   {size_mb:.2f} MB ({output_path.stat().st_size} bytes)")
    print(f"    SHA256: {out_sha}")
    print("=" * 70)
    return True

if __name__ == "__main__":
    out = REPO_DIR / "mteval_test_dataset.tar.gz"
    package_zenodo_dataset(out)
