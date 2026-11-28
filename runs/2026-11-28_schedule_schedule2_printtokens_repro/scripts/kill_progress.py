"""Where a running kill phase is in one mutant: the position, in the list of pairs that reach the mutant's line (computed
as kill() does), of the pair whose input the running program reads. usage: kill_progress.py DIR K INPUT_NAME"""
import json
import sys

D, K, INP = sys.argv[1], int(sys.argv[2]), sys.argv[3]
meta = json.load(open(f"{D}/cov_meta.json"))
keys = [(fm["name"], ln) for fm in meta for ln in fm["lines"]]
cl = json.load(open(f"{D}/clean.json"))
m = {x["k"]: x for x in json.load(open(f"{D}/mutants_all.json"))}[K]
tgt, todo = (m["file"], m["line"]), []
for line in open(f"{D}/cov.jsonl"):
    r = json.loads(line)
    if cl[r["id"]]["status"] != "pass":
        continue
    cnt = [c for side in "ab" for fc in r[side] for c in fc["l"]]
    if tgt in {keys[i % len(keys)] for i, c in enumerate(cnt) if c > 0}:
        todo.append(r["id"])
P = {p["id"]: p for p in json.load(open(f"{D}/pairs.json"))}
pos = [i for i, pid in enumerate(todo) if any((P[pid][s]["stdin"] or "").split(":", 1)[-1] == INP for s in "ab")]
print(json.dumps({"mutant": K, "todo": len(todo), "positions": pos[:20]}))
