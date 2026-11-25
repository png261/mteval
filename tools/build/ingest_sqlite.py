#!/usr/bin/env python3
"""
MTEval Factory: Ingest SQLite Large-Scale Subject (kit-sqlite-v1).
Extracts, validates, standardizes, and hashes SQLite benchmark artifacts
into the canonical MTEval subject format.
"""

import os
import json
import hashlib
import shutil
from pathlib import Path
from typing import Dict, Any, List

BASE_DIR = Path(__file__).resolve().parent
REPO_DIR = BASE_DIR.parents[1]
DEFAULT_SQLITE_SRC = Path(os.environ["MTEVAL_SQLITE_SRC"]) if os.environ.get("MTEVAL_SQLITE_SRC") else None
OUTPUT_SUBJECT_DIR = REPO_DIR / "mteval_dataset" / "subjects" / "sqlite"

def compute_sha256(file_path: Path) -> str:
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def ingest_sqlite(source_dir: Path, out_dir: Path):
    print("=" * 70)
    print("MTEVAL FACTORY: INGESTING SQLITE (TIER: LARGE / DOMAIN: DBMS)")
    print("=" * 70)
    print(f"[*] Source directory: {source_dir}")
    print(f"[*] Target directory: {out_dir}")

    if not source_dir.exists():
        raise FileNotFoundError(f"SQLite source directory not found: {source_dir}")

    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Elements NPZ & Meta
    print("[1/6] Processing coverage elements...")
    src_elem_npz = source_dir / "elements.npz"
    src_elem_meta = source_dir / "elements_meta.json"
    
    if not src_elem_npz.exists() or not src_elem_meta.exists():
        raise FileNotFoundError("Missing elements.npz or elements_meta.json in SQLite source.")

    target_elem_npz = out_dir / "elements.npz"
    target_elem_meta = out_dir / "elements_meta.json"

    if not target_elem_npz.exists() or target_elem_npz.stat().st_size != src_elem_npz.stat().st_size:
        print(f"    Copying elements.npz ({src_elem_npz.stat().st_size / (1024*1024):.1f} MB)...")
        shutil.copy2(src_elem_npz, target_elem_npz)
    else:
        print("    elements.npz is already up to date.")

    shutil.copy2(src_elem_meta, target_elem_meta)

    with open(target_elem_meta, "r", encoding="utf-8") as f:
        meta_data = json.load(f)
    print(f"    Elements: {meta_data.get('n_line'):,} lines, {meta_data.get('n_branch'):,} branches, {meta_data.get('n_func'):,} functions")

    # 2. Metamorphic Test Pairs
    print("[2/6] Processing metamorphic test pairs...")
    src_pairs = source_dir / "pairs.json"
    with open(src_pairs, "r", encoding="utf-8") as f:
        pairs_data = json.load(f)
    
    target_pairs_jsonl = out_dir / "pairs.jsonl"
    with open(target_pairs_jsonl, "w", encoding="utf-8") as f:
        for p in pairs_data:
            f.write(json.dumps(p) + "\n")
    print(f"    Standardized {len(pairs_data):,} metamorphic pairs to pairs.jsonl")

    # 3. Consolidate Mutants
    print("[3/6] Consolidating Mull mutants...")
    mutants_dir = source_dir / "mutants"
    consolidated_mutants = []
    if mutants_dir.exists():
        for m_file in sorted(mutants_dir.glob("m*.json"), key=lambda p: int(p.stem[1:]) if p.stem[1:].isdigit() else 999999):
            try:
                with open(m_file, "r", encoding="utf-8") as f:
                    m_data = json.load(f)
                    consolidated_mutants.append(m_data)
            except Exception:
                pass
    
    target_mutants = out_dir / "mutants.json"
    with open(target_mutants, "w", encoding="utf-8") as f:
        json.dump(consolidated_mutants, f, indent=2)
    print(f"    Consolidated {len(consolidated_mutants):,} mutants into mutants.json")

    # 4. Real Defects
    print("[4/6] Processing 41 Real Defects...")
    src_realbugs = source_dir / "realbugs.json"
    real_defects_list = []
    if src_realbugs.exists():
        with open(src_realbugs, "r", encoding="utf-8") as f:
            rb_raw = json.load(f)
            for bid, binfo in rb_raw.items():
                if isinstance(binfo, dict):
                    item = dict(binfo)
                    item["bug_id"] = bid
                    real_defects_list.append(item)

    target_realbugs = out_dir / "real_defects.json"
    with open(target_realbugs, "w", encoding="utf-8") as f:
        json.dump(real_defects_list, f, indent=2)
    print(f"    Standardized {len(real_defects_list):,} real defect records")

    # 5. Baseline Digests & Config
    print("[5/6] Generating subject configuration...")
    src_clean = source_dir / "clean.json"
    if src_clean.exists():
        shutil.copy2(src_clean, out_dir / "clean.json")

    mr_set = sorted(list({p.get("mr", "unknown") for p in pairs_data if "mr" in p}))

    config = {
        "subject_id": "sqlite",
        "name": "SQLite Relational Database Engine",
        "tier": "large",
        "domain": "dbms",
        "language": "c",
        "loc": 150000,
        "source_amalgamation": "sqlite3.c",
        "num_pairs": len(pairs_data),
        "num_mutants": len(consolidated_mutants),
        "num_real_defects": len(real_defects_list),
        "mrs": mr_set,
        "oracle_types": ["NoREC", "TLP", "PQS"],
        "telemetry": {
            "n_line": meta_data.get("n_line"),
            "n_branch": meta_data.get("n_branch"),
            "n_func": meta_data.get("n_func"),
            "sparse_coverage": True
        }
    }
    with open(out_dir / "config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)

    # 6. Cryptographic Manifest
    print("[6/6] Generating MANIFEST.sha256...")
    manifest_lines = []
    for fpath in sorted(out_dir.iterdir()):
        if fpath.is_file() and fpath.name != "MANIFEST.sha256":
            sha = compute_sha256(fpath)
            manifest_lines.append(f"{sha}  {fpath.name}")
    
    with open(out_dir / "MANIFEST.sha256", "w", encoding="utf-8") as f:
        f.write("\n".join(manifest_lines) + "\n")
    print(f"    Generated MANIFEST.sha256 with {len(manifest_lines)} entries")

    print("\n[✓] Ingestion of SQLite complete!")
    print(f"    Output directory: {out_dir}")
    print("=" * 70)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Ingest SQLite into MTEval canonical format")
    parser.add_argument("--src", type=Path, default=DEFAULT_SQLITE_SRC, required=DEFAULT_SQLITE_SRC is None,
                        help="Path to raw sqlite kit (or set MTEVAL_SQLITE_SRC)")
    parser.add_argument("--out", type=Path, default=OUTPUT_SUBJECT_DIR, help="Output subject directory")
    args = parser.parse_args()
    ingest_sqlite(args.src, args.out)
