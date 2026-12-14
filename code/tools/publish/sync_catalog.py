#!/usr/bin/env python3
"""Write the counts of published packages into mteval/data/catalog.json (DATASET_TODO_v2 item 2).

usage: python tools/publish/sync_catalog.py [--check] [--catalog PATH] PACKAGE.tar.gz ...

Each tarball is matched to the catalog entry whose "tarball" field equals its file name. The fields
below come from the package's subject_meta.json and the file itself; nothing else in the entry changes.
--check writes nothing, prints the differences and exits 1 if there are any.
Standard library only, so it runs on the build server next to the packages.
"""
import argparse
import hashlib
import json
import sys
import tarfile
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[2] / "mteval" / "data" / "catalog.json"


def package_fields(tar_path: Path) -> dict:
    md5, sha = hashlib.md5(), hashlib.sha256()
    with open(tar_path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            md5.update(chunk)
            sha.update(chunk)
    meta = None
    with tarfile.open(tar_path, "r|gz") as tar:  # stream: no random access needed
        for m in tar:
            if m.name.endswith("/subject_meta.json") and m.name.count("/") == 1:
                meta = json.load(tar.extractfile(m))
                break
    if meta is None:
        raise SystemExit(f"{tar_path}: no <dir>/subject_meta.json")
    seeded = meta.get("seeded_faults") or {}
    real = meta.get("real_bugs") or {}
    return {
        "num_pairs": meta["counts"]["pairs"],
        "num_mutants": meta["counts"]["mutants_run"],
        "num_killed_mutants": meta["ground_truth"]["killed_after"],
        # real bugs that were built and run (SQLite: 84 listed, 1 did not compile -> 83)
        "num_real_defects": real.get("run", 0),
        # SIR seeded faulty versions that were built (grep's v5 fault counts as seeded, not real)
        "num_seeded_faults": seeded.get("versions", 0) - len(seeded.get("not_built", [])),
        "size_bytes": tar_path.stat().st_size,
        "md5": md5.hexdigest(),
        "sha256": sha.hexdigest(),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tarballs", nargs="+", type=Path)
    ap.add_argument("--catalog", type=Path, default=CATALOG)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    cat = json.loads(a.catalog.read_text(encoding="utf-8"))
    by_tar = {s.get("tarball"): sid for sid, s in cat["subjects"].items()}
    diffs = 0
    for t in a.tarballs:
        sid = by_tar.get(t.name)
        if sid is None:
            raise SystemExit(f"{t.name}: no catalog entry has this tarball")
        entry = cat["subjects"][sid]
        for k, v in package_fields(t).items():
            if entry.get(k) != v:
                diffs += 1
                print(f"{sid}.{k}: {entry.get(k)!r} -> {v!r}")
                entry[k] = v
    if a.check:
        return 1 if diffs else 0
    a.catalog.write_text(json.dumps(cat, indent=2) + "\n", encoding="utf-8")
    print(f"{a.catalog}: {diffs} field(s) updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
