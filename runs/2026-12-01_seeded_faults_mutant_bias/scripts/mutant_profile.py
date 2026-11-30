#!/usr/bin/env python3
"""Profile of the mutants and of the SIR seeded (hand-written) faults of MTEval v1 packages. Read-only.

Usage: mutant_profile.py OUT_DIR NAME=PKG_DIR [NAME=PKG_DIR ...]

Per subject (all numbers over the valid pairs of clean.json; kills in the packages are already restricted to them):
  * operators: count, killed, kill rate; operator family (Mull names, docs "Supported Mutation Operators");
    share of the two largest operators; share of the cxx_default subset (SIR packages carry the flag);
  * reachability: mutants no valid pair reaches, reached but never killed (split: only crashes/timeouts, survived);
  * redundancy: killed mutants with the same kill set (duplicates); dynamic minimal set (Ammann et al., ICST 2014:
    one representative per kill set, keep the sets with no strict subset) and the subsumed share (Papadakis et al.,
    ISSTA 2016);
  * difficulty: p = killing pairs / valid pairs, p_reached = killing pairs / pairs that execute the mutated line, and
    q_k = probability that a random suite of k valid pairs (drawn without replacement) kills the mutant (exact
    hypergeometric), k = 25 and 100. A mutant with q_k near 0 or near 1 is the same for (almost) every suite of size
    k, so it cannot separate good suites from bad ones; only 0.05 <= q_k <= 0.95 "discriminates";
  * location: lines with mutants, largest number of mutants on one line, share of mutants on the 10 % most mutated
    lines, Gini coefficient over lines;
  * crash contamination: kill cells that are also crash/timeout cells; killed mutants whose every kill is such a cell;
  * seeded faults (faults/v<N>.json, SIR only): the same difficulty numbers, and a Mann-Whitney U test of p and q_25
    between killed mutants and detected seeded faults.
Outputs: OUT_DIR/profile_<name>.json, profile_summary.csv, operators.csv, difficulty_<name>.csv."""
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy import stats

FAMILY = {
    # relational operator replacement (Mull group cxx_comparison) and boundary changes (cxx_boundary)
    **{op: "relational" for op in ("cxx_eq_to_ne", "cxx_ne_to_eq", "cxx_lt_to_ge", "cxx_gt_to_le", "cxx_le_to_gt",
                                    "cxx_ge_to_lt")},
    **{op: "boundary" for op in ("cxx_le_to_lt", "cxx_lt_to_le", "cxx_ge_to_gt", "cxx_gt_to_ge")},
    **{op: "arithmetic" for op in ("cxx_add_to_sub", "cxx_sub_to_add", "cxx_mul_to_div", "cxx_div_to_mul",
                                    "cxx_rem_to_div", "cxx_minus_to_noop", "cxx_add_assign_to_sub_assign",
                                    "cxx_sub_assign_to_add_assign", "cxx_mul_assign_to_div_assign",
                                    "cxx_div_assign_to_mul_assign", "cxx_rem_assign_to_div_assign")},
    **{op: "increment" for op in ("cxx_pre_inc_to_pre_dec", "cxx_post_inc_to_post_dec", "cxx_pre_dec_to_pre_inc",
                                   "cxx_post_dec_to_post_inc")},
    **{op: "constant" for op in ("cxx_assign_const", "cxx_init_const")},
    **{op: "call" for op in ("cxx_remove_void_call", "cxx_replace_scalar_call", "cxx_replace_scalar_call_zr",
                              "cxx_replace_scalar_call_nz")},
    **{op: "bitwise" for op in ("cxx_and_to_or", "cxx_or_to_and", "cxx_xor_to_or", "cxx_lshift_to_rshift",
                                 "cxx_rshift_to_lshift", "cxx_bitwise_not_to_noop", "cxx_and_assign_to_or_assign",
                                 "cxx_or_assign_to_and_assign", "cxx_xor_assign_to_or_assign",
                                 "cxx_lshift_assign_to_rshift_assign", "cxx_rshift_assign_to_lshift_assign")},
    **{op: "logical" for op in ("cxx_logical_and_to_or", "cxx_logical_or_to_and", "cxx_remove_negation",
                                 "negate_mutator")},
}
KS = (25, 100)
# Mull group cxx_default = cxx_increment + cxx_arithmetic + cxx_comparison + cxx_boundary (docs "Supported Mutation
# Operators"). Packages without the cxx_default field get the flag from the operator name; on tcas, whose package has
# the field, the two agree on all 87 mutants.
CXX_DEFAULT = {"cxx_pre_inc_to_pre_dec", "cxx_post_inc_to_post_dec", "cxx_minus_to_noop", "cxx_add_to_sub",
               "cxx_sub_to_add", "cxx_mul_to_div", "cxx_div_to_mul", "cxx_rem_to_div", "cxx_eq_to_ne", "cxx_ne_to_eq",
               "cxx_le_to_gt", "cxx_lt_to_ge", "cxx_ge_to_lt", "cxx_gt_to_le", "cxx_le_to_lt", "cxx_lt_to_le",
               "cxx_ge_to_gt", "cxx_gt_to_ge"}


def jl(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def q_kill(n_pool, n_kill, k):
    """P(a random k-subset of n_pool items contains >= 1 of n_kill marked items)."""
    if n_kill <= 0:
        return 0.0
    if n_pool - n_kill < k:
        return 1.0
    lg = math.lgamma
    log_none = (lg(n_pool - n_kill + 1) - lg(n_pool - n_kill - k + 1)) - (lg(n_pool + 1) - lg(n_pool - k + 1))
    return 1.0 - math.exp(log_none)


def gini(xs):
    x = np.sort(np.asarray(xs, dtype=float))
    if x.sum() == 0:
        return 0.0
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))


def records(pkg):
    recs = jl(os.path.join(pkg, "mutants_all.json"))
    recs = list(recs.values()) if isinstance(recs, dict) else recs
    if recs and not any("kills" in r for r in recs):  # counts only in the index: per-mutant files hold the kills
        per = {}
        for f in os.listdir(os.path.join(pkg, "mutants")):
            r = jl(os.path.join(pkg, "mutants", f))
            per[r.get("mid", r.get("id"))] = r
        recs = [per.get(r.get("mid", r.get("id")), r) for r in recs]
    return recs


def n_reached(r):
    v = r.get("reached")
    return len(v) if isinstance(v, list) else int(v or 0)


def summarize(vals):
    a = np.asarray(vals, dtype=float)
    if not len(a):
        return None
    return {"n": int(len(a)), "min": float(a.min()), "q25": float(np.quantile(a, .25)), "median": float(np.median(a)),
            "q75": float(np.quantile(a, .75)), "max": float(a.max()), "mean": float(a.mean())}


def minimal_set(kill_sets):
    """kill_sets: {mutant: frozenset}. -> (distinct sets, minimal sets) per Ammann et al. 2014 (dynamic)."""
    distinct = set(kill_sets.values())
    by_size = sorted(distinct, key=len)
    minimal = [s for s in by_size if not any(o < s for o in by_size if len(o) < len(s))]
    return distinct, set(minimal)


def profile(name, pkg, out):
    clean = jl(os.path.join(pkg, "clean.json"))
    valid = {int(k) for k, v in clean.items() if str(v.get("status", "")).lower() == "pass"}
    nv = len(valid)
    recs = records(pkg)
    meta = jl(os.path.join(pkg, "subject_meta.json"))
    rows, kill_sets, per_line = [], {}, Counter()
    ops, ops_k = Counter(), Counter()
    crash_cells = kill_cells = 0
    killed_only_by_crash_cells = 0
    for r in recs:
        mid = r.get("mid", r.get("id"))
        kills = {int(x) for x in r.get("kills", [])} & valid
        crashes = {int(x) for x in (r.get("crashes") or [])} | {int(x) for x in (r.get("timedout") or [])}
        op = r.get("op", "?")
        ops[op] += 1
        per_line[r.get("elem") or f"{r.get('file')}:{r.get('line')}"] += 1
        reach = n_reached(r)
        kill_cells += len(kills)
        crash_cells += len(kills & crashes)
        if kills:
            ops_k[op] += 1
            kill_sets[mid] = frozenset(kills)
            if kills <= crashes:
                killed_only_by_crash_cells += 1
        flag = r.get("cxx_default")
        if flag is not None and bool(flag) != (op in CXX_DEFAULT):
            raise SystemExit(f"{name}: cxx_default field of {mid} disagrees with the operator name {op}")
        rows.append({"kind": "mutant", "id": mid, "op": op, "family": FAMILY.get(op, "other"),
                     "cxx_default": op in CXX_DEFAULT, "flag": flag, "reached": reach, "n_kill": len(kills),
                     "n_crash": len(crashes & valid), "p": len(kills) / nv if nv else 0.0,
                     "p_reached": (len(kills) / reach) if reach else None,
                     **{f"q{k}": q_kill(nv, len(kills), k) for k in KS}})
    # seeded faults
    frows = []
    fdir = os.path.join(pkg, "faults")
    if os.path.isdir(fdir):
        for f in sorted(os.listdir(fdir), key=lambda s: (s != "orig.json", int(s[1:-5]) if s[1:-5].isdigit() else 0)):
            fr = jl(os.path.join(fdir, f))
            v = fr.get("version", f[:-5])
            if v == "orig":
                continue
            kills = {int(x) for x in fr.get("kills", fr.get("killed", []))} & valid
            frows.append({"kind": "seeded", "id": v, "op": "", "family": "", "cxx_default": None, "reached": None,
                          "n_kill": len(kills), "n_crash": len(set(fr.get("crashes", [])) | set(fr.get("timedout", []))),
                          "p": len(kills) / nv if nv else 0.0, "p_reached": None, "built": fr.get("built"),
                          **{f"q{k}": q_kill(nv, len(kills), k) for k in KS}})
    distinct, minimal = minimal_set(kill_sets)
    killed = [x for x in rows if x["n_kill"]]
    unreached = [x for x in rows if not x["reached"]]
    reached_not_killed = [x for x in rows if x["reached"] and not x["n_kill"]]
    dup_groups = Counter(kill_sets.values())
    in_dups = sum(c for c in dup_groups.values() if c > 1)
    n_lines = len(per_line)
    top = sorted(per_line.values(), reverse=True)
    top10 = top[:max(1, math.ceil(0.1 * n_lines))]
    fam = Counter(FAMILY.get(op, "other") for op in ops.elements())
    fam_k = Counter(FAMILY.get(op, "other") for op in ops_k.elements())
    res = {
        "subject": name, "package_version": meta.get("package_version"), "mutants_meta": meta.get("mutants"),
        "valid_pairs": nv, "mutants": len(rows), "population": (meta.get("counts") or {}).get("mutants_population"),
        "operators": {op: {"n": n, "killed": ops_k[op], "family": FAMILY.get(op, "other")} for op, n in ops.most_common()},
        "families": {f: {"n": n, "killed": fam_k[f]} for f, n in fam.most_common()},
        "families_absent": sorted({"logical"} - set(fam)),
        "top2_operator_share": sum(n for _, n in ops.most_common(2)) / len(rows) if rows else None,
        "cxx_default": {"flag_present": any(x["flag"] is not None for x in rows),
                        "n": sum(1 for x in rows if x["cxx_default"]),
                        "killed": sum(1 for x in killed if x["cxx_default"])},
        "unreached": len(unreached), "reached_not_killed": len(reached_not_killed),
        "reached_not_killed_crash_only": sum(1 for x in reached_not_killed if x["n_crash"]),
        "killed": len(killed), "distinct_kill_sets": len(distinct), "mutants_in_duplicate_groups": in_dups,
        "largest_duplicate_group": max(dup_groups.values()) if dup_groups else 0,
        "minimal_sets": len(minimal), "minimal_mutants_share_of_killed": len(minimal) / len(killed) if killed else None,
        "subsumed_share_of_killed": 1 - len(minimal) / len(killed) if killed else None,
        "kill_cells": kill_cells, "kill_cells_also_crash": crash_cells,
        "killed_only_through_crash_cells": killed_only_by_crash_cells,
        "difficulty_killed": {key: summarize([x[key] for x in killed if x[key] is not None])
                              for key in ("p", "p_reached", "q25", "q100")},
        "discriminating": {f"k{k}": {"q_lt_0.05": sum(1 for x in killed if x[f"q{k}"] < .05),
                                    "between": sum(1 for x in killed if .05 <= x[f"q{k}"] <= .95),
                                    "q_gt_0.95": sum(1 for x in killed if x[f"q{k}"] > .95)} for k in KS},
        "location": {"lines_with_mutants": n_lines, "max_mutants_on_one_line": top[0] if top else 0,
                     "share_on_top10pct_lines": sum(top10) / len(rows) if rows else None, "gini_over_lines": gini(top)},
    }
    if frows:
        det = [x for x in frows if x["n_kill"]]
        res["seeded"] = {
            "versions": len(frows), "detected": len(det), "undetected": [x["id"] for x in frows if not x["n_kill"]],
            "difficulty_detected": {key: summarize([x[key] for x in det]) for key in ("p", "q25", "q100")},
            "discriminating_k25": {"q_lt_0.05": sum(1 for x in det if x["q25"] < .05),
                                   "between": sum(1 for x in det if .05 <= x["q25"] <= .95),
                                   "q_gt_0.95": sum(1 for x in det if x["q25"] > .95)},
            "detected_share": len(det) / len(frows), "mutant_killed_share": len(killed) / len(rows) if rows else None,
        }
        if len(det) >= 3 and len(killed) >= 3:
            for key in ("p", "q25"):
                u = stats.mannwhitneyu([x[key] for x in killed], [x[key] for x in det], alternative="two-sided")
                res["seeded"][f"mannwhitney_{key}_killed_mutants_vs_detected_faults"] = {
                    "U": float(u.statistic), "p_value": float(u.pvalue)}
    with open(os.path.join(out, f"profile_{name}.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    with open(os.path.join(out, f"difficulty_{name}.csv"), "w", newline="", encoding="utf-8") as f:
        cols = ["kind", "id", "op", "family", "cxx_default", "reached", "n_kill", "n_crash", "p", "p_reached", "q25", "q100"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows + frows)
    return res


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    allres = {}
    for arg in sys.argv[2:]:
        name, pkg = arg.split("=", 1)
        allres[name] = profile(name, pkg, out)
        r = allres[name]
        print(name, "mutants", r["mutants"], "killed", r["killed"], "distinct", r["distinct_kill_sets"],
              "minimal", r["minimal_sets"], "top2", round(r["top2_operator_share"], 3),
              "seeded", (r.get("seeded") or {}).get("detected"), "/", (r.get("seeded") or {}).get("versions"), flush=True)
    with open(os.path.join(out, "operators.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["subject", "operator", "family", "n", "killed", "kill_rate"])
        for name, r in allres.items():
            for op, d in r["operators"].items():
                w.writerow([name, op, d["family"], d["n"], d["killed"], round(d["killed"] / d["n"], 4)])
    keys = ["valid_pairs", "mutants", "population", "killed", "unreached", "reached_not_killed",
            "reached_not_killed_crash_only", "distinct_kill_sets", "mutants_in_duplicate_groups",
            "largest_duplicate_group", "minimal_sets", "subsumed_share_of_killed", "top2_operator_share",
            "kill_cells", "kill_cells_also_crash", "killed_only_through_crash_cells"]
    with open(os.path.join(out, "profile_summary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["subject"] + keys + ["cxx_default_n", "seeded_versions", "seeded_detected", "disc_k25_between",
                                         "disc_k25_lt05", "disc_k25_gt95"])
        for name, r in allres.items():
            s = r.get("seeded") or {}
            d = r["discriminating"]["k25"]
            w.writerow([name] + [r[k] for k in keys] + [r["cxx_default"]["n"], s.get("versions"), s.get("detected"),
                                                       d["between"], d["q_lt_0.05"], d["q_gt_0.95"]])


if __name__ == "__main__":
    main()
