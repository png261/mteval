#!/usr/bin/env python3
"""Dataset audit summary per package (paper Section III-F, sec:quality).

Runs `mteval.dataset.quality.audit_dataset` (manifest hashes and the sample-suite metric check included) on each
package and tabulates errors, warnings and the measured values behind them.

Usage (from code/):
  python experiments/run_audit_summary.py <dir>/mteval_{sqlite,duckdb,replace,totinfo,tcas}_v1
Output: experiments/outputs/audit_summary.{md,json}
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from mteval.dataset.quality import audit_dataset

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"


def summarize(path: str) -> dict:
    rep = audit_dataset(path, live_exec_test=True, verify_hashes=True)
    d = rep.to_dict()
    m = d["metrics"]
    return {
        "package": Path(path).name,
        "subject": d["subject_id"],
        "passed": d["passed"],
        "n_errors": d["n_errors"],
        "n_warnings": d["n_warnings"],
        "errors": [f["check_id"] for f in d["findings"] if f["level"] == "error"],
        "warnings": {f["check_id"]: f["message"] for f in d["findings"] if f["level"] == "warn"},
        "manifest_files": m.get("manifest_files"),
        "n_killed_mutants": m.get("n_killed_mutants"),
        "killed_only_via_crash_cells": m.get("killed_only_via_crash_cells"),
        "crash_dominated_mutants": m.get("crash_dominated_mutants"),
        "n_mutants": m.get("n_mutants"),
        "reached_rate": m.get("reached_rate"),
        "n_lines": m.get("n_lines"),
        "identical_arm_rate_sampled": m.get("identical_arm_rate"),
        "sample_metrics": m.get("sample_metrics"),
        "duration_s": d["duration_s"],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("packages", nargs="+")
    a = ap.parse_args()
    rows = [summarize(p) for p in a.packages]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    json.dump(rows, open(OUTPUT_DIR / "audit_summary.json", "w"), indent=1)
    md = ["# Dataset audit per package", "",
          "| Subject | Errors | Warnings | Files hashed | Killed only via crash cells | Crash-dominated mutants | Reached | "
          "Identical arms (sampled, lines + hits) |",
          "|:---|---:|:---|---:|---:|---:|---:|---:|"]
    for r in rows:
        md.append(f"| {r['subject']} | {r['n_errors']} | {', '.join(r['warnings']) or '-'} | {r['manifest_files']} | "
                  f"{r['killed_only_via_crash_cells']} / {r['n_killed_mutants']} | {r['crash_dominated_mutants']} / {r['n_mutants']} | "
                  f"{100 * r['reached_rate']:.0f}% | {100 * r['identical_arm_rate_sampled']:.0f}% |")
    md += ["", "## Warning messages", ""]
    for r in rows:
        for cid, msg in r["warnings"].items():
            md.append(f"- {r['subject']} {cid}: {msg}")
    (OUTPUT_DIR / "audit_summary.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
