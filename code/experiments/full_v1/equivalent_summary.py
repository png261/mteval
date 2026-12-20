#!/usr/bin/env python3
"""Compare the mutants found equivalent (equivalent_mutants.py) with the kills of the data packages.

usage: equivalent_summary.py SUBJECTS_DIR RESULTS_DIR OUT_DIR
Writes equivalent_mutants.csv (one row per equivalent mutant) and equivalent_summary.csv (one row per system).
kill = the relation is violated for a valid pair; strict kill = without crash, timeout and (Z3) SAE pairs."""
import csv, glob, json, os, sys

SUB, RES, OUT = sys.argv[1:4]
SYS = ["sqlite", "duckdb", "z3", "grep", "replace", "print_tokens", "print_tokens2", "schedule", "schedule2", "totinfo", "tcas"]
rows, summ = [], []
for s in SYS:
    r, bad, missed = {}, 0, None
    for f in glob.glob(f"{RES}/{s.replace('print_', 'print')}.json") + glob.glob(f"{RES}/{s}_*.json"):
        j = json.load(open(f))
        r.update(j["mutants"])
        bad += len(j["errors"])
    muts = json.load(open(f"{SUB}/{s}/mutants_all.json"))
    pairs = json.load(open(f"{SUB}/{s}/pairs.json"))
    pairs = pairs if isinstance(pairs, list) else pairs["pairs"]
    ok = {i for i, p in enumerate(pairs) if p.get("valid", True)}
    sae = {i for i, p in enumerate(pairs) if s == "z3" and "sae" in str(p.get("mr_id", p.get("mr", ""))).lower()}
    c = dict(system=s, mutants=len(muts), compared=0, reached=0, equivalent=0, equivalent_reached=0, killed=0, strict_killed=0,
             equivalent_killed=0, equivalent_strict_killed=0, errors=bad)
    for m in muts:
        k = set(m["kills"]) & ok
        st = k - set(m["crashes"]) - set(m["timedout"]) - sae
        eq = r.get(m["id"])
        c["compared"] += eq is not None
        c["reached"] += bool(m["reached"]); c["killed"] += bool(k); c["strict_killed"] += bool(st)
        if eq:
            c["equivalent"] += 1; c["equivalent_reached"] += bool(m["reached"])
            c["equivalent_killed"] += bool(k); c["equivalent_strict_killed"] += bool(st)
            rows.append(dict(system=s, mid=m["mid"], op=m["op"], file=m["file"], line=m["line"], reached=int(bool(m["reached"])),
                             killed=int(bool(k)), strict_killed=int(bool(st))))
    summ.append(c)
summ.append({k: "total" if k == "system" else sum(x[k] for x in summ) for k in summ[0]})
for name, t in (("equivalent_mutants", rows), ("equivalent_summary", summ)):
    with open(f"{OUT}/{name}.csv", "w", newline="\n") as f:
        w = csv.DictWriter(f, t[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(t)
for x in summ:
    print(*x.values())
