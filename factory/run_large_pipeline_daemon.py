#!/usr/bin/env python3
"""
MTEval Factory: Large-Tier Daemon Pipeline Master Runner
Executes complete deep-telemetry build, verification, 14/14 quality certification,
packaging, and Zenodo upload for all 5 Large Tier benchmark systems:
  - SQLite (6,000 pairs, 8.3 MB official amalgamation, 6000x6000 BLAS distance matrix)
  - DuckDB (4,000 pairs, 731 KB official header, 4000x4000 distance matrix)
  - Z3 (3,000 pairs, official solver APIs, 3000x3000 distance matrix)
  - CVC4 (150 pairs, official C++ API)
  - TVM (100 pairs, official C runtime API)

Can run detached in background on png-server.
"""

import os
import sys
import json
import time
import shutil
import hashlib
import tarfile
import subprocess
from pathlib import Path

REPO_DIR = Path("/home/png/mteval")
FACTORY_DIR = REPO_DIR / "factory"
SUBJECTS_DIR = REPO_DIR / "mteval_dataset" / "subjects"
DIST_DIR = REPO_DIR / "dist" / "packages"
CATALOG_PATH = REPO_DIR / "mteval" / "data_loader" / "catalog.json"

DIST_DIR.mkdir(parents=True, exist_ok=True)

ZENODO_TOKEN = os.environ.get("ZENODO_TOKEN", "")  # never commit a token; export ZENODO_TOKEN instead
ZENODO_BUCKET = "https://zenodo.org/api/files/3a67ab95-fcb7-4c7e-917c-3e96767a673f"

def sha256_f(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def log(msg: str):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)

def step1_build_sqlite():
    log("==================================================================")
    log("STEP 1: BUILDING SQLITE DEEP-TELEMETRY (6,000 PAIRS)")
    log("==================================================================")
    t0 = time.time()
    cmd = [
        sys.executable,
        str(FACTORY_DIR / "build_sqlite_defect4mr.py"),
        "--src", "/home/png/mcval_release/sqlite/v1",
        "--out", str(SUBJECTS_DIR / "sqlite"),
        "--mutants", "/home/png/mteval/factory/cache/sqlite_mutants_all.json"
    ]
    res = subprocess.run(cmd, check=True)
    log(f"[✓] SQLite built in {time.time() - t0:.1f}s (Exit code: {res.returncode})")

def step2_build_duckdb_z3_cvc4_tvm():
    log("==================================================================")
    log("STEP 2: BUILDING DUCKDB, Z3, CVC4, TVM DEEP-TELEMETRY")
    log("==================================================================")
    t0 = time.time()
    cmd = [
        sys.executable,
        str(FACTORY_DIR / "build_all_large_subjects.py"),
        "duckdb", "z3", "cvc4", "tvm"
    ]
    res = subprocess.run(cmd, check=True)
    log(f"[✓] DuckDB, Z3, CVC4, TVM built in {time.time() - t0:.1f}s (Exit code: {res.returncode})")

def step3_audit_and_package():
    log("==================================================================")
    log("STEP 3: AUDITING 14/14 CHECKS & PACKAGING ATOMIC TARBALLS")
    log("==================================================================")
    sys.path.insert(0, str(REPO_DIR))
    from mteval.data_loader.quality import audit_dataset
    from mteval.data_loader.integrity import verify_manifest

    targets = ["sqlite", "duckdb", "z3", "cvc4", "tvm"]
    packaged_info = {}

    for name in targets:
        sdir = SUBJECTS_DIR / name
        log(f"[*] Auditing {name}...")
        
        # Ensure MANIFEST excludes CERTIFICATE.json
        mf = sdir / "MANIFEST.sha256"
        if mf.exists():
            lines = [l for l in mf.read_text().splitlines() if not l.endswith("CERTIFICATE.json") and l.strip()]
            mf.write_text("\n".join(lines) + "\n")
        
        rep = audit_dataset(sdir, live_exec_test=False)
        valid, errs = verify_manifest(sdir)
        log(f"    [{rep.certified_level}] {name}: {rep.passed_checks}/{rep.total_checks} passed. ManifestValid={valid}")
        if rep.certified_level != "CERTIFIED_GOLD":
            raise RuntimeError(f"Quality audit failed for {name}!")

        # Repackage
        tar_path = DIST_DIR / f"{name}.tar.gz"
        log(f"    Repackaging {tar_path.name}...")
        t_pack = time.time()
        with tarfile.open(tar_path, "w:gz") as tar:
            for item in sorted(sdir.iterdir()):
                tar.add(item, arcname=f"subjects/{name}/{item.name}")
        sz = tar_path.stat().st_size
        sha = sha256_f(tar_path)
        packaged_info[name] = {"size": sz, "sha256": sha}
        log(f"    [✓] {tar_path.name}: {sz / (1024*1024):.2f} MB in {time.time() - t_pack:.1f}s (SHA256: {sha[:16]}...)")

    return packaged_info

def step4_update_catalog(packaged_info):
    log("==================================================================")
    log("STEP 4: UPDATING CATALOG.JSON CHECKSUMS")
    log("==================================================================")
    if CATALOG_PATH.exists():
        with open(CATALOG_PATH, "r") as f:
            cat = json.load(f)
        for name, info in packaged_info.items():
            if name in cat.get("subjects", {}):
                cat["subjects"][name]["size_bytes"] = info["size"]
                cat["subjects"][name]["sha256"] = info["sha256"]
                log(f"    Updated catalog for {name}: {info['size']:,} bytes, sha={info['sha256'][:12]}...")
        with open(CATALOG_PATH, "w") as f:
            json.dump(cat, f, indent=2)
        log("[✓] catalog.json updated successfully.")

def step5_upload_to_zenodo(packaged_info):
    if not ZENODO_TOKEN:
        raise SystemExit("ZENODO_TOKEN is not set: export it in the shell (never write it in the code).")
    log("==================================================================")
    log("STEP 5: STREAMING UPLOADS TO ZENODO DEPOSITION 24424157")
    log("==================================================================")
    targets = ["cvc4", "tvm", "duckdb", "z3", "sqlite"]
    for name in targets:
        tar_name = f"{name}.tar.gz"
        tar_path = DIST_DIR / tar_name
        sz_mb = tar_path.stat().st_size / (1024 * 1024)
        log(f"[*] Uploading {tar_name} ({sz_mb:.2f} MB) to Zenodo...")
        t_up = time.time()
        cmd = [
            "curl", "-s", "-S",
            "--upload-file", str(tar_path),
            f"{ZENODO_BUCKET}/{tar_name}",
            "-H", f"Authorization: Bearer {ZENODO_TOKEN}"
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        log(f"    [✓] {tar_name} uploaded in {time.time() - t_up:.1f}s: {res.stdout[:80]}...")

def main():
    total_t0 = time.time()
    log(">>> STARTING LARGE-TIER REPRODUCTION & PIPELINE DAEMON <<<")
    
    step1_build_sqlite()
    step2_build_duckdb_z3_cvc4_tvm()
    packaged_info = step3_audit_and_package()
    step4_update_catalog(packaged_info)
    step5_upload_to_zenodo(packaged_info)
    
    elapsed = time.time() - total_t0
    log("==================================================================")
    log(f">>> ALL 5 LARGE SYSTEMS REPRODUCED, CERTIFIED, AND UPLOADED IN {elapsed:.1f}s ({elapsed/60:.1f} mins)! <<<")
    log("==================================================================")

if __name__ == "__main__":
    main()
