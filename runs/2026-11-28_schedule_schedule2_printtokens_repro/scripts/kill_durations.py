"""Kill-phase time of every print_tokens mutant of the L3 run, from the modification times of the records: the pipeline
ran m0..m44 (and m45) one after another from the "clean done" line of its log; each part of pt_kill_part.sh ran its list
in order from the start line of its log. duration(k) = mtime(k) - mtime(previous record of the same runner).
usage: kill_durations.py R OUT_JSON"""
import json
import os
import re
import sys
from datetime import datetime

R, OUT = sys.argv[1:3]
D = f"{R}/L3/sir_build/pairs/printtokens_xie/mutants"
t = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timestamp()
mt = {int(f[:-5]): os.path.getmtime(os.path.join(D, f)) for f in os.listdir(D) if f.endswith(".json")}
log = open(f"{R}/logs/L3_printtokens_pipeline.log").read()
runs = [("pipeline", t(re.search(r"^(\S+ \S+) clean done$", log, re.M).group(1)), [k for k in sorted(mt) if k <= 45])]
parts = json.load(open(f"{R}/logs/L3_printtokens_parts.json"))["parts"]
for i, ks in enumerate(parts):
    lg = open(f"{R}/logs/L3_printtokens_part{i}.log").read()
    start = re.findall(rf"^(\S+ \S+) part {i}/", lg, re.M)[-1]  # the last start line (part 2 was started twice)
    runs.append((f"part{i}", t(start), ks))
dur, by = {}, {}
for name, t0, ks in runs:
    prev = t0
    for k in ks:
        if k not in mt:
            continue
        dur[k] = round(mt[k] - prev, 1)
        by[k] = name
        prev = mt[k]
res = {"seconds": {str(k): dur[k] for k in sorted(dur)}, "runner": {str(k): by[k] for k in sorted(by)},
       "total_s": round(sum(dur.values())), "longest": sorted(((v, k) for k, v in dur.items()), reverse=True)[:12]}
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps({"mutants": len(dur), "total_min": round(res["total_s"] / 60), "longest_min": [(k, round(v / 60, 1)) for v, k in res["longest"]]}))
