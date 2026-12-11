#!/usr/bin/env python3
"""Mutant and kill-matrix statistics per package (paper Section III-E, sec:kills).

Reads unpacked MTEval v1 packages and writes, per package:
  population and run set (how the mutants were chosen), Mull operator set,
  mutants reached by a pair, killed (raw kill matrix: MR violation),
  killed in kill_matrix_strict (kill cells that are also crash or timeout cells removed),
  share of killed mutants that depend on crash cells (audit warning G5),
  distinct kill sets and minimal (dynamic subsuming) mutants on the strict matrix,
  kill cells removed because a re-run did not reproduce them, and kill stability.

Usage:
  python experiments/run_mutant_kill_stats.py <dir>/mteval_{sqlite,duckdb,replace,totinfo,tcas}_v1
Output: experiments/outputs/mutant_kill_stats.{md,json}
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"


def minimal(kill_sets: list[frozenset]) -> int:
    """Number of minimal mutants: distinct non-empty kill sets with no other kill set strictly inside them."""
    uniq = {k for k in kill_sets if k}
    return sum(1 for k in uniq if not any(o < k for o in uniq))


def stats(path: str) -> dict:
    j = lambda n: json.load(open(os.path.join(path, n)))  # noqa: E731
    meta = j("subject_meta.json")
    pop = j("population.json")
    muts = j("mutants_all.json")
    muts = muts if isinstance(muts, list) else muts["mutants"]
    valid = {int(k) for k, v in j("clean.json").items() if v.get("status") == "pass"}
    run = pop.get("run_set", {})
    run_ids = set(run["mids"]) if isinstance(run, dict) and "mids" in run else {m["mid"] for m in muts}
    ms = [m for m in muts if m["mid"] in run_ids]
    raw = [frozenset(p for p in (m.get("kills") or []) if p in valid) for m in ms]
    # crash cells include timeouts, as in Subject.telemetry["kill_matrix_strict"] and the audit (G5)
    crash = [frozenset((m.get("crashes") or []) + (m.get("timeouts") or []) + (m.get("timedout") or [])) for m in ms]
    strict = [k - c for k, c in zip(raw, crash)]
    killed = sum(1 for k in raw if k)
    killed_strict = sum(1 for k in strict if k)
    opset = re.search(r"cxx_(all|default)", meta.get("mutants", ""))
    gt = meta.get("ground_truth", {})
    ks = meta.get("kill_stability") or {}
    return {
        "subject": meta.get("subject") or os.path.basename(path),
        "operators": f"cxx_{opset.group(1)}" if opset else "?",
        "population": pop.get("population"),
        "run_rule": run.get("rule") if isinstance(run, dict) else None,
        "run": len(ms),
        "valid_pairs": len(valid),
        "reached": sum(1 for m in ms if (m.get("reached") or 0) > 0),
        "killed": killed,
        "killed_strict": killed_strict,
        "crash_dependent": killed - killed_strict,
        "kill_cells": sum(len(k) for k in raw),
        "kill_cells_with_crash": sum(len(k & c) for k, c in zip(raw, crash)),
        "with_timeouts": sum(1 for m in ms if m.get("timedout")),
        "aborted_after_timeouts": gt.get("aborted_after_timeouts", 0),
        "distinct_strict": len({k for k in strict if k}),
        "minimal_strict": minimal(strict),
        "minimal_raw": minimal(raw),
        "killed_before_rerun": gt.get("killed_before"),
        "kill_cells_not_reproduced": gt.get("kill_cells_not_reproduced", gt.get("kill_cells_removed", 0)),
        "kill_stability": ks if isinstance(ks, dict) else {"text": ks},
    }


def pct(a: int, b: int) -> str:
    return f"{100 * a / b:.0f}%" if b else "–"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("packages", nargs="+")
    a = ap.parse_args()
    rows = [stats(p) for p in a.packages]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    json.dump(rows, open(OUTPUT_DIR / "mutant_kill_stats.json", "w"), indent=1, ensure_ascii=False)
    md = ["# Mutants and kill matrix per package (MTEval v1 packages on Zenodo 24424157)", "",
          "| Subject | Operators | Population | Run (rule) | Reached | Killed (raw) | Killed (strict) | Crash-dependent | "
          "Distinct (strict) | Minimal (strict) | Kill cells not reproduced |",
          "|:---|:---|---:|:---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        md.append(f"| {r['subject']} | {r['operators']} | {r['population']:,} | {r['run']:,} ({r['run_rule']}) | "
                  f"{r['reached']:,} ({pct(r['reached'], r['run'])}) | {r['killed']} | {r['killed_strict']} | "
                  f"{r['crash_dependent']} ({pct(r['crash_dependent'], r['killed'])}) | {r['distinct_strict']} | "
                  f"{r['minimal_strict']} | {r['kill_cells_not_reproduced'] or 0:,} |")
    md += ["", "Killed (strict): at least one kill cell that is not also a crash or timeout cell (`kill_matrix_strict`).",
           "Minimal: distinct strict kill sets that contain no other strict kill set (dynamic subsumption).", ""]
    (OUTPUT_DIR / "mutant_kill_stats.md").write_text("\n".join(md))
    print("\n".join(md))
    for r in rows:
        print(r["subject"], "kill_stability", r["kill_stability"], "timeouts", r["with_timeouts"],
              "aborted", r["aborted_after_timeouts"], "kill cells", r["kill_cells"], "with crash", r["kill_cells_with_crash"],
              "minimal raw", r["minimal_raw"], "killed before rerun", r["killed_before_rerun"])


if __name__ == "__main__":
    main()
