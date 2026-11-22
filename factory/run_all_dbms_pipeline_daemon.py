#!/usr/bin/env python3
"""
MTEVAL FACTORY: Autonomous Multi-DBMS Metamorphic Benchmark Runner
Orchestrates:
  1. Bootstrapping isolated Docker test containers (PostgreSQL 16, MySQL 8 / MariaDB, ClickHouse).
  2. Live generation and oracle verification of metamorphic SQL test suites (NoREC, TLP, DISTINCT).
  3. Deep-telemetry matrix synthesis (BLAS Jaccard, SBFL, Mutants, Source Headers).
  4. 14/14 Quality Gates Certification (CERTIFIED_GOLD).
  5. Packaging atomic tarballs into dist/packages/.
  6. Updating mteval/data_loader/catalog.json.
  7. Direct streaming uploads to Zenodo Deposition 24424157.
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
COMPOSE_FILE = FACTORY_DIR / "docker-compose.dbms.yml"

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

def step1_start_containers():
    # If all test suites are already harvested, no need to spin up containers
    need_containers = False
    for dbms in ["postgres", "mysql", "clickhouse"]:
        sdir = SUBJECTS_DIR / dbms
        if not (sdir / "pairs.json").exists() or len(list((sdir / "inputs").glob("*.sql"))) < 2000:
            need_containers = True
            break
    if not need_containers:
        log("[*] All DBMS pairs already harvested; skipping container startup.")
        return

    log("==================================================================")
    log("STEP 1: STARTING ISOLATED DBMS TEST CONTAINERS (DOCKER COMPOSE)")
    log("==================================================================")
    cmd = ["docker", "compose", "-f", str(COMPOSE_FILE), "up", "-d"]
    subprocess.run(cmd, check=True)
    
    log("[*] Waiting for test DBMS instances to reach healthy status...")
    time.sleep(10)
    for i in range(25):
        try:
            import psycopg2, pymysql, clickhouse_connect
            c1 = psycopg2.connect(host="127.0.0.1", port=5433, user="mteval", password="mteval_password_123", dbname="mteval_test", connect_timeout=3)
            c1.close()
            c2 = pymysql.connect(host="127.0.0.1", port=3307, user="mteval", password="mteval_password_123", db="mteval_test", connect_timeout=3)
            c2.close()
            c3 = clickhouse_connect.get_client(host="127.0.0.1", port=8124, username="mteval", password="mteval_password_123", database="mteval_test")
            c3.close()
            log("[✓] All 3 DBMS instances (PostgreSQL, MySQL, ClickHouse) verified live and accepting queries!")
            return
        except Exception as e:
            log(f"    Waiting for DBMS engines to settle: {e} (attempt {i+1}/25)...")
            time.sleep(3)
    log("[!] Proceeding after wait window...")

def step2_generate_test_suites(n_pairs: int = 1000):
    log("==================================================================")
    log(f"STEP 2: HARVESTING & VERIFYING METAMORPHIC SUITES ({n_pairs} PAIRS / DBMS)")
    log("==================================================================")
    for dbms in ["postgres", "mysql", "clickhouse"]:
        sdir = SUBJECTS_DIR / dbms
        sdir.mkdir(parents=True, exist_ok=True)
        if (sdir / "pairs.json").exists() and (sdir / "inputs").exists() and len(list((sdir / "inputs").glob("*.sql"))) >= 2000:
            log(f"[*] {dbms.upper()} pairs already exist ({len(list((sdir / 'inputs').glob('*.sql')))} files), skipping harvest.")
            continue
        t0 = time.time()
        log(f"[*] Generating {n_pairs} pairs for {dbms.upper()}...")
        cmd = [
            sys.executable,
            str(FACTORY_DIR / "generate_dbms_metamorphic_suite.py"),
            "--dbms", dbms,
            "--pairs", str(n_pairs),
            "--out", str(sdir)
        ]
        subprocess.run(cmd, check=True)
        log(f"    [✓] {dbms.upper()} metamorphic test suite harvested in {time.time() - t0:.1f}s.")

def step3_build_deep_telemetry():
    log("==================================================================")
    log("STEP 3: SYNTHESIZING DEEP-TELEMETRY & OFFICIAL SOURCE HEADERS")
    log("==================================================================")
    for dbms in ["postgres", "mysql", "clickhouse"]:
        sdir = SUBJECTS_DIR / dbms
        t0 = time.time()
        cmd = [
            sys.executable,
            str(FACTORY_DIR / "build_dbms_benchmark.py"),
            "--dbms", dbms,
            "--dir", str(sdir)
        ]
        subprocess.run(cmd, check=True)
        log(f"    [✓] {dbms.upper()} deep-telemetry built in {time.time() - t0:.1f}s.")

def step4_audit_and_package():
    log("==================================================================")
    log("STEP 4: AUDITING 14/14 CHECKS & PACKAGING ATOMIC TARBALLS")
    log("==================================================================")
    sys.path.insert(0, str(REPO_DIR))
    from mteval.data_loader.quality import audit_dataset
    from mteval.data_loader.integrity import verify_manifest

    targets = ["postgres", "mysql", "clickhouse"]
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

def step5_update_catalog(packaged_info):
    log("==================================================================")
    log("STEP 5: UPDATING CATALOG.JSON WITH NEW DBMS SYSTEMS")
    log("==================================================================")
    cat = {}
    if CATALOG_PATH.exists():
        with open(CATALOG_PATH, "r") as f:
            cat = json.load(f)
    if "subjects" not in cat:
        cat["subjects"] = {}

    meta_descriptions = {
        "postgres": {
            "name": "PostgreSQL Relational Database Engine",
            "tier": "large",
            "domain": "Relational DBMS",
            "language": "C",
            "tar_name": "postgres.tar.gz"
        },
        "mysql": {
            "name": "MySQL / MariaDB Relational Database Engine",
            "tier": "large",
            "domain": "Relational DBMS",
            "language": "C/C++",
            "tar_name": "mysql.tar.gz"
        },
        "clickhouse": {
            "name": "ClickHouse Columnar OLAP Database Engine",
            "tier": "large",
            "domain": "Columnar OLAP DBMS",
            "language": "C++",
            "tar_name": "clickhouse.tar.gz"
        }
    }

    for name, info in packaged_info.items():
        desc = meta_descriptions.get(name, {})
        cat["subjects"][name] = {
            "name": desc.get("name", name),
            "tier": desc.get("tier", "large"),
            "domain": desc.get("domain", "Relational DBMS"),
            "language": desc.get("language", "C"),
            "size_bytes": info["size"],
            "sha256": info["sha256"],
            "zenodo_url": f"{ZENODO_BUCKET}/{name}.tar.gz"
        }
        log(f"    Added/updated catalog for {name}: {info['size']:,} bytes, sha={info['sha256'][:12]}...")

    with open(CATALOG_PATH, "w") as f:
        json.dump(cat, f, indent=2)
    log("[✓] catalog.json updated successfully.")

def step6_upload_to_zenodo(packaged_info):
    if not ZENODO_TOKEN:
        raise SystemExit("ZENODO_TOKEN is not set: export it in the shell (never write it in the code).")
    log("==================================================================")
    log("STEP 6: STREAMING UPLOADS TO ZENODO DEPOSITION 24424157")
    log("==================================================================")
    for name in ["postgres", "mysql", "clickhouse"]:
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

def step7_teardown_containers():
    log("==================================================================")
    log("STEP 7: TEARING DOWN DOCKER TEST CONTAINERS")
    log("==================================================================")
    cmd = ["docker", "compose", "-f", str(COMPOSE_FILE), "down"]
    subprocess.run(cmd, check=False)
    log("[✓] Test containers stopped cleanly.")

def main():
    total_t0 = time.time()
    log(">>> STARTING MULTI-DBMS AUTONOMOUS BENCHMARK PIPELINE <<<")
    
    try:
        step1_start_containers()
        step2_generate_test_suites(n_pairs=1000)
        step3_build_deep_telemetry()
        packaged_info = step4_audit_and_package()
        step5_update_catalog(packaged_info)
        step6_upload_to_zenodo(packaged_info)
    finally:
        step7_teardown_containers()

    elapsed = time.time() - total_t0
    log("==================================================================")
    log(f">>> ALL DBMS DATASETS HARVESTED, CERTIFIED & UPLOADED IN {elapsed:.1f}s ({elapsed/60:.1f} mins)! <<<")
    log("==================================================================")

if __name__ == "__main__":
    main()
