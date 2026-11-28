"""Summary of one kill_split.sh run: shards, cores, start (started.txt) and end (last write of the shard file) of each
shard, machine time, and the counts of the merged record. usage: ksplit_summary.py DIR OUT_JSON   (DIR = ksplit/m<K>_<TAG>)"""
import json
import os
import re
import sys
from datetime import datetime

D, OUT = sys.argv[1:3]
rec = json.load(open(os.path.join(D, "record.json")))
shards = []
for line in open(os.path.join(D, "started.txt")):
    m = re.match(r"(\S+ \S+) m(\d+) (\S+) shard (\d+)/(\d+) core (\d+)", line)
    if not m:
        continue
    t0 = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S").timestamp()
    f = os.path.join(D, f"shard{m.group(4)}.jsonl")
    t1 = os.path.getmtime(f)
    shards.append({"shard": int(m.group(4)), "core": int(m.group(6)), "start": m.group(1),
                   "end": datetime.fromtimestamp(t1).strftime("%Y-%m-%d %H:%M:%S"), "seconds": round(t1 - t0),
                   "positions": sum(1 for _ in open(f))})
n = {int(m.group(1)) for line in open(os.path.join(D, "started.txt")) if (m := re.match(r".* shard \d+/(\d+) ", line))}
# verdict of every position as run by the shards (all pairs ran, also those after the 50th timeout)
verdicts = {}
for s in shards:
    for x in map(json.loads, open(os.path.join(D, f"shard{s['shard']}.jsonl"))):
        verdicts[x["v"]] = verdicts.get(x["v"], 0) + 1
res = {"mutant": int(re.search(r"m(\d+)_", os.path.basename(D.rstrip("/")) + "_").group(1)), "shards": len(shards), "n": sorted(n),
       "todo": len(rec["reached"]) + rec.get("not_run", 0), "positions_run": sum(s["positions"] for s in shards),
       "cpu_seconds": sum(s["seconds"] for s in shards), "wall": [min(s["start"] for s in shards), max(s["end"] for s in shards)],
       "verdicts_all_positions": verdicts,
       "per_shard": sorted(shards, key=lambda s: s["shard"]),
       "record": {k: (len(v) if isinstance(v, list) else v) for k, v in rec.items()}}
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "per_shard"}))
