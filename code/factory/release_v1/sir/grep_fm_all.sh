#!/usr/bin/env bash
# fault-matrix check of SIR grep v1..v5 on core 28, then a one-line summary per version
cd $HOME/sir_build
G=$HOME/sir_mirror/ctc/ResearchTests/SIR/grep
for v in v1 v2 v3 v4 v5; do
  rm -rf work/grep_$v; mkdir -p work/grep_$v
  taskset -c 28 nice python3 scripts/grep_faultmatrix.py $G $v work/grep_$v > /dev/null 2>&1
  python3 - "$v" <<'PY'
import json, sys
v = sys.argv[1]
r = json.load(open(f"work/grep_{v}/faultmatrix_{v}.json")); pf = r["per_fault"]; n = r["tests"]
ok = [x for x in pf.values() if "agree" in x]
full = sum(1 for x in ok if x["agree"] == f"{n}/{n}")
cells = sum(int(x["agree"].split("/")[0]) for x in ok)
print(v, "tests", n, "unparsable", r["unparsable"], "faults", len(pf), "fully_agreeing", full,
      "cells %.2f%%" % (100 * cells / max(len(ok) * n, 1)),
      {k: (x.get("agree"), x.get("failing_ours"), x.get("failing_sir")) for k, x in pf.items() if x.get("agree") != f"{n}/{n}"}, flush=True)
PY
done
