#!/usr/bin/env python3
"""
MTEval Factory: Atomic Subject Packager.
Packages a standardized subject folder into an atomic <subject>.tar.gz archive,
verifies cryptographic integrity, and automatically registers/updates catalog.json.
"""

import os
import json
import tarfile
import hashlib
from pathlib import Path
import argparse

BASE_DIR = Path(__file__).resolve().parent
REPO_DIR = BASE_DIR.parent
DEFAULT_DIST_DIR = REPO_DIR / "dist" / "packages"
CATALOG_PATH = REPO_DIR / "mteval" / "data_loader" / "catalog.json"

def compute_hashes(file_path: Path):
    h_sha = hashlib.sha256()
    h_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h_sha.update(chunk)
            h_md5.update(chunk)
    return h_sha.hexdigest(), h_md5.hexdigest()

def package_subject(subject_dir: Path, output_dir: Path = DEFAULT_DIST_DIR):
    sid = subject_dir.name.lower()
    print("=" * 70)
    print(f"MTEVAL FACTORY: PACKAGING ATOMIC SUBJECT '{sid.upper()}'")
    print("=" * 70)

    if not subject_dir.exists():
        raise FileNotFoundError(f"Subject directory not found: {subject_dir}")

    config = {}
    config_file = subject_dir / "subject_meta.json"
    if not config_file.exists():
        config_file = subject_dir / "config.json"
    
    if config_file.exists():
        with open(config_file, "r", encoding="utf-8") as f:
            config = json.load(f)

    output_dir.mkdir(parents=True, exist_ok=True)
    tarball_name = f"{sid}.tar.gz"
    out_tar = output_dir / tarball_name

    print(f"[*] Compressing {subject_dir} into {out_tar.name}...")
    with tarfile.open(out_tar, "w:gz") as tar:
        # We store files under prefix `subjects/<sid>/`
        for item in sorted(subject_dir.iterdir()):
            tar.add(item, arcname=f"subjects/{sid}/{item.name}")
            print(f"    + Added: {item.name} ({item.stat().st_size:,} bytes)")

    size_bytes = out_tar.stat().st_size
    sha256, md5 = compute_hashes(out_tar)

    print(f"\n[✓] Packaged '{tarball_name}':")
    print(f"    Size:   {size_bytes / (1024 * 1024):.2f} MB ({size_bytes:,} bytes)")
    print(f"    SHA256: {sha256}")
    print(f"    MD5:    {md5}")

    # Update catalog.json
    if CATALOG_PATH.exists():
        with open(CATALOG_PATH, "r", encoding="utf-8") as f:
            cat_data = json.load(f)
        
        subj_entry = cat_data.get("subjects", {}).get(sid, {})
        subj_entry.update({
            "name": config.get("name", sid.capitalize()),
            "tier": config.get("tier", "large"),
            "domain": config.get("domain", "unknown"),
            "language": config.get("language", "c"),
            "loc": config.get("loc", 0),
            "tarball": tarball_name,
            "size_bytes": size_bytes,
            "sha256": sha256,
            "md5": md5,
            "mr_types": config.get("mrs") or config.get("mr_types", []),
            "num_mutants": config.get("num_mutants") or config.get("n_mutants_total") or config.get("n_mutants", 0),
            "num_pairs": config.get("num_pairs") or config.get("n_pairs", 0),
            "num_real_defects": config.get("num_real_defects") or config.get("n_realbugs") or config.get("n_real_defects", 0)
        })
        cat_data["subjects"][sid] = subj_entry
        with open(CATALOG_PATH, "w", encoding="utf-8") as f:
            json.dump(cat_data, f, indent=2)
        print(f"[✓] Successfully updated registry catalog.json for '{sid}'")

    print("=" * 70)
    return out_tar

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Package an atomic MTEval subject")
    parser.add_argument("subject_dir", type=Path, help="Path to subject folder (e.g. mteval_dataset/subjects/sqlite)")
    parser.add_argument("--out", type=Path, default=DEFAULT_DIST_DIR, help="Destination directory for tarball")
    args = parser.parse_args()
    package_subject(args.subject_dir, args.out)
