#!/usr/bin/env python3
"""
MTEval Factory: General Ingestion & Packaging for Server Benchmark Subjects.
Processes DuckDB, Z3, CVC4, TVM, and SQLite from the server release/vsmoke trees,
standardizes to MTEval canonical format, verifies SHA-256, packages atomic tarballs,
and registers in catalog.json.
"""

import os
import json
import shutil
import hashlib
import tarfile
from pathlib import Path
from typing import Dict, Any, List

REPO_DIR = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_DIR / "dist" / "packages"
SUBJECTS_OUT = REPO_DIR / "mteval_dataset" / "subjects"
CATALOG_PATH = REPO_DIR / "mteval" / "data_loader" / "catalog.json"

SUBJECT_SPECS = {
    "sqlite": {
        "tier": "large",
        "domain": "dbms",
        "language": "c",
        "loc": 150000,
        "name": "SQLite Database Engine",
        "path_candidates": [
            Path("/home/png/mcval_release/sqlite/v1"),
            REPO_DIR / "mteval_dataset" / "subjects" / "sqlite",
            Path("/Users/png/01. Project/Detai1.Chapter09/metamorphic/paper/common/data/sqlite")
        ]
    },
    "duckdb": {
        "tier": "large",
        "domain": "dbms",
        "language": "cpp",
        "loc": 250000,
        "name": "DuckDB Columnar DBMS",
        "path_candidates": [
            Path("/home/png/kitbuild/smoke2/rel/duckdb/vsmoke"),
            Path("/home/png/mcval_duck/out"),
            Path("/Users/png/01. Project/Detai1.Chapter09/metamorphic/paper/common/data/duckdb")
        ]
    },
    "z3": {
        "tier": "large",
        "domain": "solvers",
        "language": "cpp",
        "loc": 450000,
        "name": "Z3 SMT Solver",
        "path_candidates": [
            Path("/home/png/kitbuild/smoke2/rel/z3/vsmoke"),
            Path("/home/png/mcval_z3/out")
        ]
    },
    "cvc4": {
        "tier": "large",
        "domain": "solvers",
        "language": "cpp",
        "loc": 380000,
        "name": "CVC4 SMT Solver",
        "path_candidates": [
            Path("/home/png/kitbuild/smoke2/rel/cvc4/vsmoke"),
            Path("/home/png/mcval_cvc4/out")
        ]
    },
    "tvm": {
        "tier": "large",
        "domain": "compilers",
        "language": "cpp",
        "loc": 200000,
        "name": "Apache TVM Tensor Compiler",
        "path_candidates": [
            Path("/home/png/kitbuild/smoke2/rel/tvm/vsmoke"),
            Path("/home/png/mcval_tvm/out")
        ]
    }
}

def compute_hashes(file_path: Path):
    h_sha = hashlib.sha256()
    h_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h_sha.update(chunk)
            h_md5.update(chunk)
    return h_sha.hexdigest(), h_md5.hexdigest()

def find_source_dir(sid: str) -> Path:
    spec = SUBJECT_SPECS.get(sid, {})
    for candidate in spec.get("path_candidates", []):
        if candidate.exists() and (candidate / "elements.npz").exists():
            return candidate
    raise FileNotFoundError(f"No valid source directory found for '{sid}' with elements.npz")

def ingest_subject(sid: str, src_dir: Path, target_dir: Path) -> Dict[str, Any]:
    print(f"\n[*] INGESTING '{sid.upper()}' from {src_dir}...")
    target_dir.mkdir(parents=True, exist_ok=True)
    spec = SUBJECT_SPECS[sid]

    # 1. Elements NPZ
    src_elem_npz = src_dir / "elements.npz"
    src_elem_meta = src_dir / "elements_meta.json"
    dest_elem_npz = target_dir / "elements.npz"
    dest_elem_meta = target_dir / "elements_meta.json"

    if not dest_elem_npz.exists() or dest_elem_npz.stat().st_size != src_elem_npz.stat().st_size:
        print(f"    Copying elements.npz ({src_elem_npz.stat().st_size / (1024*1024):.1f} MB)...")
        shutil.copy2(src_elem_npz, dest_elem_npz)
    if src_elem_meta.exists():
        shutil.copy2(src_elem_meta, dest_elem_meta)
        meta_data = json.load(open(dest_elem_meta))
    else:
        meta_data = {}

    # 2. Pairs
    src_pairs = src_dir / "pairs.json"
    dest_pairs_jsonl = target_dir / "pairs.jsonl"
    pairs_count = 0
    mr_set = set()
    if src_pairs.exists():
        pairs_data = json.load(open(src_pairs))
        pairs_count = len(pairs_data)
        with open(dest_pairs_jsonl, "w", encoding="utf-8") as f:
            for p in pairs_data:
                f.write(json.dumps(p) + "\n")
                if "mr" in p:
                    mr_set.add(p["mr"])
        print(f"    Standardized {pairs_count:,} pairs (MRs: {sorted(list(mr_set))})")

    # 3. Mutants
    src_mutants = src_dir / "mutants_all.json"
    dest_mutants = target_dir / "mutants.json"
    mutants_count = 0
    if src_mutants.exists():
        shutil.copy2(src_mutants, dest_mutants)
        m_data = json.load(open(dest_mutants))
        mutants_count = len(m_data) if isinstance(m_data, list) else len(m_data.keys())
    elif (src_dir / "mutants.json").exists():
        shutil.copy2(src_dir / "mutants.json", dest_mutants)
        m_data = json.load(open(dest_mutants))
        mutants_count = len(m_data) if isinstance(m_data, list) else len(m_data.keys())
    print(f"    Mutants count: {mutants_count:,}")

    # 4. Clean execution baselines
    src_clean = src_dir / "clean.json"
    if src_clean.exists():
        shutil.copy2(src_clean, target_dir / "clean.json")

    # 5. Real bugs if present
    real_bugs_count = 0
    for rbug_name in ["real_defects.json", "realbugs.json", "defect.json"]:
        if (src_dir / rbug_name).exists():
            shutil.copy2(src_dir / rbug_name, target_dir / "real_defects.json")
            try:
                rb_data = json.load(open(target_dir / "real_defects.json"))
                real_bugs_count = len(rb_data) if isinstance(rb_data, list) else len(rb_data.keys())
            except Exception:
                pass
            break

    # 6. Config
    config = {
        "subject_id": sid,
        "name": spec["name"],
        "tier": spec["tier"],
        "domain": spec["domain"],
        "language": spec["language"],
        "loc": spec["loc"],
        "num_pairs": pairs_count,
        "num_mutants": mutants_count,
        "num_real_defects": real_bugs_count,
        "mrs": sorted(list(mr_set)),
        "telemetry": {
            "n_line": meta_data.get("n_line"),
            "n_branch": meta_data.get("n_branch"),
            "n_func": meta_data.get("n_func"),
            "sparse_coverage": True
        }
    }
    with open(target_dir / "config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

    # 7. MANIFEST.sha256
    manifest_lines = []
    for fpath in sorted(target_dir.iterdir()):
        if fpath.is_file() and fpath.name != "MANIFEST.sha256":
            sha, _ = compute_hashes(fpath)
            manifest_lines.append(f"{sha}  {fpath.name}")
    with open(target_dir / "MANIFEST.sha256", "w", encoding="utf-8") as f:
        f.write("\n".join(manifest_lines) + "\n")

    print(f"[✓] Standardized '{sid}' successfully into {target_dir}")
    return config

def package_atomic_subject(sid: str, subject_dir: Path, out_tar_dir: Path) -> Path:
    out_tar_dir.mkdir(parents=True, exist_ok=True)
    tarball_name = f"{sid}.tar.gz"
    out_tar = out_tar_dir / tarball_name

    print(f"[*] Packaging atomic package '{tarball_name}'...")
    with tarfile.open(out_tar, "w:gz") as tar:
        for item in sorted(subject_dir.iterdir()):
            tar.add(item, arcname=f"subjects/{sid}/{item.name}")

    sha256, md5 = compute_hashes(out_tar)
    size_bytes = out_tar.stat().st_size
    print(f"    + Created: {tarball_name} ({size_bytes / (1024*1024):.2f} MB)")
    print(f"    + SHA256:  {sha256}")

    # Update catalog
    if CATALOG_PATH.exists():
        with open(CATALOG_PATH, "r", encoding="utf-8") as f:
            cat_data = json.load(f)
        
        cfg = json.load(open(subject_dir / "config.json"))
        subj_entry = cat_data.get("subjects", {}).get(sid, {})
        subj_entry.update({
            "name": cfg.get("name", sid.capitalize()),
            "tier": cfg.get("tier", "large"),
            "domain": cfg.get("domain", "unknown"),
            "language": cfg.get("language", "c"),
            "loc": cfg.get("loc", 0),
            "tarball": tarball_name,
            "size_bytes": size_bytes,
            "sha256": sha256,
            "md5": md5,
            "mr_types": cfg.get("mrs", []),
            "num_mutants": cfg.get("num_mutants", 0),
            "num_pairs": cfg.get("num_pairs", 0),
            "num_real_defects": cfg.get("num_real_defects", 0)
        })
        cat_data["subjects"][sid] = subj_entry
        with open(CATALOG_PATH, "w", encoding="utf-8") as f:
            json.dump(cat_data, f, indent=2)

    return out_tar

def main():
    print("=" * 70)
    print("MTEVAL SERVER: BATCH PROCESSING ALL REMAINING TIER-1 LARGE SYSTEMS")
    print("=" * 70)

    processed = []
    for sid in ["sqlite", "duckdb", "z3", "cvc4", "tvm"]:
        try:
            src = find_source_dir(sid)
            target = SUBJECTS_OUT / sid
            config = ingest_subject(sid, src, target)
            tar_path = package_atomic_subject(sid, target, DIST_DIR)
            
            # Also deploy to local cache (~/.cache/mteval/subjects/<sid>)
            cache_subj = Path.home() / ".cache" / "mteval" / "subjects" / sid
            cache_subj.mkdir(parents=True, exist_ok=True)
            for f in target.iterdir():
                if f.is_file():
                    shutil.copy2(f, cache_subj / f.name)
            
            processed.append(sid)
        except Exception as e:
            print(f"[✗] Failed processing '{sid}': {e}")

    print("\n" + "=" * 70)
    print(f"[✓] BATCH INGESTION FINISHED! Processed {len(processed)} subjects: {processed}")
    print("=" * 70)

if __name__ == "__main__":
    main()
