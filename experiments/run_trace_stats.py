#!/usr/bin/env python3
"""Per-arm coverage statistics per package (paper Section III-D, sec:collection).

Per package, over valid pairs: element universe (lines, branches, functions), mean share of lines covered by one arm,
mean share of lines covered by exactly one arm (symmetric difference, the per-pair MC view), share of pairs whose
two arms cover identical lines, and the size of elements.npz.

Usage (from code/):
  python experiments/run_trace_stats.py <dir>/mteval_{sqlite,duckdb,replace,totinfo,tcas}_v1
Output: experiments/outputs/trace_stats.{md,json}
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"


def stats(path: str) -> dict:
    j = lambda n: json.load(open(os.path.join(path, n)))  # noqa: E731
    meta = j("subject_meta.json")
    em = j("elements_meta.json")
    valid = sorted(int(k) for k, v in j("clean.json").items() if v.get("status") == "pass")
    z = np.load(os.path.join(path, "elements.npz"))
    names = set(z.files)
    n = em["n_line"]
    arm, diff, same = [], [], 0
    for p in valid:
        a = set(z[f"{p}_a_line"].tolist()) if f"{p}_a_line" in names else set()
        b = set(z[f"{p}_b_line"].tolist()) if f"{p}_b_line" in names else set()
        arm += [len(a) / n, len(b) / n]
        diff.append(len(a ^ b) / n)
        same += a == b
    return {
        "subject": meta.get("subject"),
        "release": meta.get("release"),
        "toolchain_coverage": (meta.get("toolchain") or {}).get("coverage"),
        "side_timeout_s": (meta.get("runtime") or {}).get("side_timeout_s"),
        "n_line": n, "n_branch": em.get("n_branch"), "n_func": em.get("n_func"),
        "valid_pairs": len(valid),
        "mean_arm_line_share": float(np.mean(arm)),
        "mean_one_arm_only_share": float(np.mean(diff)),
        "identical_arm_lines_share": same / len(valid),
        "elements_npz_mb": os.path.getsize(os.path.join(path, "elements.npz")) / 1e6,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("packages", nargs="+")
    a = ap.parse_args()
    rows = [stats(p) for p in a.packages]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    json.dump(rows, open(OUTPUT_DIR / "trace_stats.json", "w"), indent=1)
    md = ["# Per-arm coverage per package", "",
          "| Subject | Lines / branches / functions | Valid pairs | Lines per arm (mean) | Lines in one arm only (mean) | "
          "Pairs with identical arm lines | elements.npz | Side timeout |",
          "|:---|:---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        md.append(f"| {r['subject']} | {r['n_line']:,} / {r['n_branch']:,} / {r['n_func']:,} | {r['valid_pairs']:,} | "
                  f"{100 * r['mean_arm_line_share']:.1f}% | {100 * r['mean_one_arm_only_share']:.2f}% | "
                  f"{100 * r['identical_arm_lines_share']:.0f}% | {r['elements_npz_mb']:.1f} MB | {r['side_timeout_s']} s |")
    (OUTPUT_DIR / "trace_stats.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
