"""Summary of the rerun_cells.py results for DATASET_TODO_v2 items 5 and 15 (large systems). Standard library only.
usage: dtodo_summary.py RES_DIR KIT_ROOT [SUBJ=SUFFIX ...]   (RES_DIR/<subj>_d5<suffix>/results, _d15<suffix>; KIT_ROOT/<subj>/clean.json)
  e.g. duckdb=c6 reads the DuckDB runs with 6 CPUs (the CPU count of the original run; DuckDB sets its threads from it)
  item 15, a pair is unstable when its 5 runs on the original program differ (status or output digest) from each other
           or from the stored clean run (status pass, MR holds);
  item 5,  a strict kill cell is flaky when any of its 3 runs is not a kill without crash or timeout.
Rates come with a 95% Wilson interval; with no event, the upper bound is close to 3/n.
"""
import glob
import json
import math
import os
import sys

RES, KIT = sys.argv[1], sys.argv[2]
SUFFIX = dict(a.split("=", 1) for a in sys.argv[3:])


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def cells(subj, item):
    for f in sorted(glob.glob(os.path.join(RES, f"{subj}_{item}{SUFFIX.get(subj, '')}", "results", "*.json"))):
        u = json.load(open(f))
        for pid, runs in u["runs"].items():
            yield u, int(pid), runs


def rate(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {100 * k / max(n, 1):.2f}% [95% CI {100 * lo:.2f}, {100 * hi:.2f}]"


out = {}
for subj in ("sqlite", "duckdb", "z3"):
    clean = json.load(open(os.path.join(KIT, subj, "clean.json")))
    bad15, n15 = [], 0
    for u, pid, runs in cells(subj, "d15"):
        n15 += 1
        ref = clean[str(pid)].get("dg")
        if any(r["st"] != ["ok", "ok"] or r["fail"] or r["dg"] != ref for r in runs):
            bad15.append({"pid": pid, "runs": [(r["st"], r["fail"], r["dg"] == ref) for r in runs]})
    bad5, n5 = [], 0
    for u, pid, runs in cells(subj, "d5"):
        n5 += 1
        if not all(r["fail"] and r["st"] == ["ok", "ok"] for r in runs):
            bad5.append({"mutant": u["mutant"], "pid": pid, "runs": [(r["st"], r["fail"]) for r in runs]})
    out[subj] = {"item15_pairs": n15, "item15_unstable": bad15, "item5_cells": n5, "item5_flaky": bad5}
    print(f"{subj}: item 15 unstable pairs {rate(len(bad15), n15)}; item 5 flaky kill cells {rate(len(bad5), n5)}")
json.dump(out, open(os.path.join(RES, "summary_d5_d15" + "".join(f"_{k}{v}" for k, v in SUFFIX.items()) + ".json"), "w"), indent=1)
