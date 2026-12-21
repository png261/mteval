#!/usr/bin/env python3
"""MR and test-pair statistics per package (paper Section III-C, sec:mrs).

Per package and MR: pairs, valid pairs (clean.json status 'pass'), invalid pairs by status,
pairs whose source and follow-up inputs are identical, published suites (suite 1..10) and their sizes.

Usage (from code/):
  python experiments/run_pair_stats.py <dir>/mteval_{sqlite,duckdb,replace,totinfo,tcas}_v1
Output: experiments/outputs/pair_stats.{md,json}
"""
from __future__ import annotations

import argparse
import json
import os
from collections import Counter, defaultdict
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"


def stats(path: str) -> dict:
    j = lambda n: json.load(open(os.path.join(path, n)))  # noqa: E731
    meta = j("subject_meta.json")
    pairs = j("pairs.json")
    clean = {int(k): v.get("status") for k, v in j("clean.json").items()}
    per = defaultdict(lambda: {"pairs": 0, "valid": 0, "invalid": Counter(), "identical": 0, "suites": defaultdict(int)})
    for p in pairs:
        d = per[p["mr"]]
        d["pairs"] += 1
        st = clean.get(p["id"], "missing")
        if st == "pass":
            d["valid"] += 1
        else:
            d["invalid"][st] += 1
        if p.get("a") == p.get("b"):
            d["identical"] += 1
        if p.get("suite", 0):
            d["suites"][p["suite"]] += 1
    out = {"subject": meta.get("subject"), "release": meta.get("release"), "mrs": {}}
    for mr, d in sorted(per.items()):
        sizes = sorted(d["suites"].values())
        out["mrs"][mr] = {"pairs": d["pairs"], "valid": d["valid"], "invalid": dict(d["invalid"]), "identical": d["identical"],
                          "n_suites": len(sizes), "suite_size_min": sizes[0] if sizes else 0, "suite_size_max": sizes[-1] if sizes else 0,
                          "in_suites": sum(sizes)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("packages", nargs="+")
    a = ap.parse_args()
    rows = [stats(p) for p in a.packages]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    json.dump(rows, open(OUTPUT_DIR / "pair_stats.json", "w"), indent=1)
    md = ["# MRs and test pairs per package", "",
          "| Subject | MR | Pairs | Valid | Invalid (status) | Identical a = b | Suites x size | Pairs in suites |",
          "|:---|:---|---:|---:|:---|---:|:---|---:|"]
    for r in rows:
        for mr, d in r["mrs"].items():
            size = f"{d['suite_size_min']}" + (f"-{d['suite_size_max']}" if d["suite_size_max"] != d["suite_size_min"] else "")
            md.append(f"| {r['subject']} | {mr} | {d['pairs']} | {d['valid']} | {d['invalid'] or ''} | {d['identical']} | "
                      f"{d['n_suites']} x {size} | {d['in_suites']} |")
    (OUTPUT_DIR / "pair_stats.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
