"""Re-run listed (mutant, pair) cells of a large system and keep the status of each side (DATASET_TODO_v2 items 1, 5, 15).

Runs inside dc_<subject> with SUBJ set, with the same runner as the mutant run (mull_km.py; fork-server for SQLite and
DuckDB when FSRV is set, plain runs for Z3). Unlike mutants/<k>.json, the result keeps each side's status
(ok / sig<N> / timeout / prefix_crash), so an out-of-memory kill (sig9) is told apart from other crashes.
usage: rerun_cells.py MULL_CODE_DIR KIT_DIR TASKS.jsonl OUT_DIR
  TASKS.jsonl: one unit per line {"id", "mutant": Mull id, or null for the original program, "pids": [...], "repeat": n}
  Any number of workers may share OUT_DIR: a unit is claimed with mkdir OUT_DIR/claims/<id> and written to
  OUT_DIR/results/<id>.json; finished units are skipped, so a restart resumes (delete claims that have no result first).
"""
import hashlib
import json
import os
import sys
import time

sys.path.insert(0, sys.argv[1])
import mull_km as mk  # noqa: E402

KIT, TASKS, OUT = map(os.path.abspath, sys.argv[2:5])
pairs = {p["id"]: p for p in mk.load_pairs(KIT)}
for d in ("claims", "results"):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)
WORK = f"/tmp/rc/w{os.getpid()}"
if mk.FSRV:
    os.makedirs("/tmp/rc", exist_ok=True)
    mk.prefix_file("/tmp/rc", pairs)  # the kit dir is mounted read-only


def digest(a, b):  # as mk.run_pair
    return hashlib.sha1((a.get("text", "\n".join(a.get("lines", []))) + "\x00" + b.get("text", "\n".join(b.get("lines", [])))).encode()).hexdigest()


def run_unit(u):
    runs = {pid: [] for pid in u["pids"]}
    for _ in range(u["repeat"]):
        if mk.FSRV:
            r = mk.run_sides_fsrv({f"p{pid}{s}": pairs[pid][s] for pid in u["pids"] for s in "ab"}, u["mutant"], WORK)
            for pid in u["pids"]:
                a, b = r[f"p{pid}a"], r[f"p{pid}b"]
                runs[pid].append({"st": [a["st"], b["st"]], "fail": mk.harness_fails(pairs[pid]["mr"], a, b),
                                  "t": round(a["t"] + b["t"], 3), "dg": digest(a, b),
                                  **({"prefix_hang": True} if a["prefix_hang"] else {}),
                                  **({"over_budget": True} if a["over_budget"] else {})})
        else:
            for pid in u["pids"]:
                r = mk.run_pair(pairs[pid], u["mutant"])
                runs[pid].append({k: r[k] for k in ("st", "fail", "t", "dg")})
    return runs


for line in open(TASKS):
    u = json.loads(line)
    res = os.path.join(OUT, "results", f"{u['id']}.json")
    if os.path.exists(res):
        continue
    try:
        os.mkdir(os.path.join(OUT, "claims", u["id"]))
    except FileExistsError:
        continue
    t0 = time.time()
    runs = run_unit(u)
    mk.jdump(dict(u, runs={str(p): v for p, v in runs.items()}, t_unit=round(time.time() - t0, 1), subj=mk.SUBJ,
                  t_side=mk.T_SIDE, fsrv=bool(mk.FSRV), mem=os.environ.get("MEM")), res)
    mk.log(u["id"], len(u["pids"]), "cells x", u["repeat"], round(time.time() - t0, 1), "s")
mk.log("no unit left in", TASKS)
