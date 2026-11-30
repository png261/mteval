#!/usr/bin/env python3
"""One summary file with every number the reports of 01/12/2026 quote (read by the Word builders; nothing is retyped).

Usage: summarize_bias.py RESULTS_DIR SQLITE_PKG DUCKDB_PKG   -> RESULTS_DIR/summary.json
Reads profile/profile_<s>.json, seeded/seeded_tables.json, sensitivity/sens_<s>.json (merged from the run folders),
sqlancer_bug_counts.json, and the subject_meta.json / realbugs.json of the two DBMS packages (read-only).

Claim checks (the conclusions of the second group report, slide 12): for each subject, design and ground truth,
  mc_line_beats_stmt  delta-tau(MC_line - C_stmt) has a 95 % bootstrap CI above 0
  mc_hit_beats_stmt   the same for mc_hit
  mc_family_top       the best metric is MC_line, MC_branch or mc_hit
 'holds' / 'fails' (CI below 0 or another metric on top) / 'unclear' (CI contains 0) / 'undefined' (ground truth
 constant over the suites)."""
import json
import os
import sys
from collections import Counter

R, SQLITE, DUCKDB = sys.argv[1:4]
SUBJ = ["tcas", "totinfo", "replace", "schedule", "schedule2", "printtokens", "sqlite", "duckdb"]
GTS = ["G1_MS_mt", "G2_MS_min", "G3_MS_dedup", "G4_MS_core", "G5_MS_default", "G6_MS_opbal", "G7_MS_strict",
       "G8_FD_seeded"]
SHOW = ["C_stmt", "C_branch", "MC_line", "MC_branch", "mc_hit", "BCMD", "ED_jaccard", "MTcov", "C_diff", "D_info",
        "D_exec"]
MCF = {"MC_line", "MC_branch", "mc_hit"}


def jl(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return json.load(f)


def check(m, met):
    if m[met]["dlo"] > 0:
        return "holds"
    if m[met]["dhi"] < 0:
        return "fails"
    return "unclear"


out = {"profile": {}, "sensitivity": {}, "claims": {}, "agreement": {}}
for s in SUBJ:
    out["profile"][s] = jl(R, "profile", f"profile_{s}.json")
out["seeded"] = jl(R, "seeded", "seeded_tables.json")
out["sqlancer"] = jl(R, "sqlancer_bug_counts.json")
for s, pkg in (("sqlite", SQLITE), ("duckdb", DUCKDB)):
    m = jl(pkg, "subject_meta.json")
    out[f"{s}_meta"] = {k: m.get(k) for k in ("package_version", "mutants", "ground_truth", "real_bugs", "counts",
                                               "limitations")}
rb = jl(SQLITE, "realbugs.json")
agg = Counter()
for v in rb.values():
    for k, c in (v.get("counts") or {}).items():
        agg[k] += c
out["sqlite_realbugs"] = {"entries": len(rb), "run": sum(1 for v in rb.values() if v.get("status") == "ok"),
                          "detected": [{"id": k, "title": v.get("title"), "oracle": v.get("oracle"),
                                        "pairs": len(v.get("detect", []))} for k, v in rb.items() if v.get("detect")],
                          "bug_test_reproduces": sum(1 for v in rb.values() if v.get("bug_test_reproduces")),
                          "cells": dict(agg)}
for s in SUBJ:
    d = jl(R, "sensitivity", f"sens_{s}.json")
    out["sensitivity"][s] = {"info": d["info"], "k": d["k"], "suites_cross": d["suites_cross"],
                             "suites_per_mr": d["suites_per_mr"], "boot": d["boot"], "designs": {}}
    for design, ds in d["designs"].items():
        dd = {"parts": ds["parts"], "gt": {}}
        for g in GTS:
            v = ds["gt"].get(g)
            if v is None:
                dd["gt"][g] = {"defined": False, "why": "not available for this subject"}
                continue
            if not v.get("defined"):
                if g == "G5_MS_default" and s in ("sqlite", "duckdb"):
                    why = "every mutant is cxx_default: same as G1"
                elif max(v.get("unique_values") or [0]) == 0:
                    why = "not available for this subject"
                else:
                    why = "constant over the suites"
                dd["gt"][g] = {"defined": False, "why": why}
                continue
            m = v["metrics"]
            dd["gt"][g] = {"defined": True, "tau_with_G1": v["tau_with_G1"],
                           "ranking_tau_vs_G1": v.get("ranking_tau_vs_G1"), "top": v["ranking"][:3],
                           "metrics": {x: {k: round(m[x][k], 4) for k in ("tau", "lo", "hi", "dtau", "dlo", "dhi")}
                                       for x in SHOW},
                           "claims": {"mc_line_beats_stmt": check(m, "MC_line"), "mc_hit_beats_stmt": check(m, "mc_hit"),
                                      "mc_family_top": "holds" if v["ranking"][0] in MCF else "fails"}}
        out["sensitivity"][s]["designs"][design] = dd
# claim tallies over subjects, per design and ground truth
for design in ("cross", "within"):
    out["claims"][design] = {}
    out["agreement"][design] = {}
    for g in GTS:
        tal = {c: Counter() for c in ("mc_line_beats_stmt", "mc_hit_beats_stmt", "mc_family_top")}
        ag, tg = [], []
        for s in SUBJ:
            v = out["sensitivity"][s]["designs"].get(design, {}).get("gt", {}).get(g, {"defined": False})
            for c in tal:
                tal[c][v["claims"][c] if v.get("defined") else "undefined"] += 1
            if v.get("defined") and g != "G1_MS_mt":
                ag.append(v["ranking_tau_vs_G1"])
                tg.append(v["tau_with_G1"])
        out["claims"][design][g] = {c: dict(t) for c, t in tal.items()}
        if ag:
            ag_s, tg_s = sorted(ag), sorted(tg)
            out["agreement"][design][g] = {"n_subjects": len(ag), "ranking_tau_min": ag_s[0],
                                           "ranking_tau_median": ag_s[len(ag_s) // 2], "ranking_tau_max": ag_s[-1],
                                           "gt_tau_with_G1_min": tg_s[0], "gt_tau_with_G1_median": tg_s[len(tg_s) // 2],
                                           "gt_tau_with_G1_max": tg_s[-1]}
def clean(o):
    """NaN (a metric or ground truth constant over the suites) -> null, so the file is valid JSON for any reader."""
    if isinstance(o, float) and o != o:
        return None
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [clean(v) for v in o]
    return o


with open(os.path.join(R, "summary.json"), "w", encoding="utf-8") as f:
    json.dump(clean(out), f, indent=1, ensure_ascii=False, allow_nan=False)
for design in ("cross", "within"):
    print("==", design)
    for g in GTS:
        print(f"  {g:14s}", out["claims"][design][g]["mc_line_beats_stmt"], "| agreement:", out["agreement"][design].get(g))
