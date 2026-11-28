"""Per-mutant verdict transitions (reference -> rebuilt) for mutants not aborted in either run.
usage: trans_by_mutant.py RAW_DIR REF_PKG [TOP]"""
import json, os, sys
from collections import Counter
RAW, REF = sys.argv[1], sys.argv[2]; TOP = int(sys.argv[3]) if len(sys.argv) > 3 else 12
idx = {p["id"]: i for i, p in enumerate(json.load(open(f"{RAW}/pairs.json")))}
ref = {m["mid"]: m for m in json.load(open(f"{REF}/mutants_all.json"))}
rows = []
for f in os.listdir(f"{RAW}/mutants"):
    k = int(f.split(".")[0]); r = json.load(open(f"{RAW}/mutants/{f}")); m = ref[k]
    if r.get("aborted_after_timeouts") or m.get("aborted_after_timeouts"):
        continue
    ks, cs, ts = set(m["kills"]), set(m["crashes"]), set(m["timedout"]); ok, oc, ot = ({idx[x] for x in r[key]} for key in ("killed", "crashed", "timedout"))
    c = Counter()
    for pid in r["reached"]:
        i = idx[pid]
        a = "killed" if i in ks else "crash" if i in cs else "timeout" if i in ts else "survived"
        b = "killed" if i in ok else "crash" if i in oc else "timeout" if i in ot else "survived"
        if a != b:
            c[f"{a}->{b}"] += 1
    if c:
        rows.append((sum(c.values()), k, dict(c)))
rows.sort(reverse=True)
tot = sum(r[0] for r in rows)
print(json.dumps({"mutants_with_diff": len(rows), "diff_cells": tot}))
for n, k, c in rows[:TOP]:
    print(k, n, json.dumps(c))
