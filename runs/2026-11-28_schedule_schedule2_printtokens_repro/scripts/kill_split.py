"""The kill phase of ONE mutant split over shards (print_tokens m45: its 6,384 pairs take ~6.7 h on one core, because
with the 16 MB stdout cap its sides crash after ~1.8 s instead of timing out, so MAX_TO never stops it).

The functions of the pipeline are used as they are: /w/scripts/sir_pipeline.py is executed without its last line (the
phase dispatcher), with argv "kill DIR", so run(), pairs(), jd(), MAX_TO, T_SIDE, OUT_CAP and sir_rel are the ones of
the pipeline. The list of pairs that reach the mutant's line is computed with the code of kill() (copied below).
  run:   pairs todo[SHARD::N] (positions in todo order), both sides with run(); one JSON line per pair in OUT_JSONL
         (resumable: positions already written are skipped). With --limit L only positions < L are run.
  merge: the lines of all shards, in todo order, through the loop of kill(): reached, timedout (stop after MAX_TO
         timeouts: aborted_after_timeouts, not_run), crashed, killed. Writes the record with the pipeline's jd(), in
         the format of mutants/<k>.json. With --limit L the record must be complete before position L (an abort).
usage (inside dc_sqlite with the mounts and env of the kill phase):
  kill_split.py run DIR K SHARD N OUT_JSONL [--limit L]
  kill_split.py merge DIR K SHARDS_GLOB OUT_JSON [--limit L]"""
import glob
import json
import os
import sys

MODE, DIRARG, K = sys.argv[1], sys.argv[2], int(sys.argv[3])
LIMIT = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
SRC = "/w/scripts/sir_pipeline.py"
code = open(SRC).read().rstrip("\n").split("\n")
assert code[-1].startswith('{"build": build'), "unexpected last line of sir_pipeline.py"
argv, sys.argv = sys.argv, [SRC, "kill", DIRARG]
ns = {"__file__": SRC, "__name__": "sir_pipeline_split"}
exec(compile("\n".join(code[:-1]) + "\n", SRC, "exec"), ns)
sys.argv = argv
DIR, run, jl, jd, MAX_TO, sir_rel = ns["DIR"], ns["run"], ns["jl"], ns["jd"], ns["MAX_TO"], ns["sir_rel"]

# --- as kill(): the valid pairs that reach each line
meta = jl(os.path.join(DIR, "cov_meta.json"))
keys = [(fm["name"], ln) for fm in meta for ln in fm["lines"]]
cl = jl(os.path.join(DIR, "clean.json"))
reach = {}
for l in open(os.path.join(DIR, "cov.jsonl")):
    r = json.loads(l)
    if cl[r["id"]]["status"] != "pass":
        continue
    cnt = [c for side in "ab" for fc in r[side] for c in fc["l"]]
    na = len(keys)
    hit = {keys[i % na] for i, c in enumerate(cnt) if c > 0}
    for k in hit:
        reach.setdefault(k, []).append(r["id"])
P = {p["id"]: p for p in ns["pairs"]()}
m = {x["k"]: x for x in jl(os.path.join(DIR, "mutants_all.json"))}[K]
todo = reach.get((m["file"], m["line"]), [])
n = len(todo) if LIMIT is None else min(LIMIT, len(todo))

if MODE == "run":
    SHARD, N, OUT = int(argv[4]), int(argv[5]), argv[6]
    exe = os.path.join(ns["B"], "mull", "prog_mull")
    env = dict(os.environ)
    env[m["id"]] = "1"
    done = {json.loads(x)["j"] for x in open(OUT)} if os.path.exists(OUT) else set()
    with open(OUT, "a") as fo:
        for j in range(SHARD, n, N):
            if j in done:
                continue
            p = P[todo[j]]
            a, b = run(exe, p["a"], env), run(exe, p["b"], env)
            v = ("T" if "timeout" in (a["st"], b["st"]) else "C" if "signal" in (a["st"], b["st"])
                 else "S" if sir_rel.check(p["rel"], p["info"], a["out"], b["out"]) else "K")
            fo.write(json.dumps({"j": j, "id": todo[j], "v": v}) + "\n")
            fo.flush()
    ns["log"]("split", K, "shard", SHARD, "of", N, "done", len(range(SHARD, n, N)), "pairs")
elif MODE == "merge":
    PAT, OUT = argv[4], argv[5]
    got = {}
    for f in sorted(glob.glob(PAT)):
        for x in map(json.loads, open(f)):
            assert got.get(x["j"], x)["v"] == x["v"], f"position {x['j']} written twice with different verdicts"
            assert todo[x["j"]] == x["id"], f"position {x['j']} is not pair {x['id']}"
            got[x["j"]] = x
    # --- the loop of kill()
    rec = {"reached": [], "killed": [], "crashed": [], "timedout": []}
    complete = False
    for n_run, pid in enumerate(todo):
        if n_run >= n:
            break
        assert n_run in got, f"position {n_run} missing"
        v = got[n_run]["v"]
        rec["reached"].append(pid)
        if v == "T":
            rec["timedout"].append(pid)
            if MAX_TO and len(rec["timedout"]) >= MAX_TO:
                rec["aborted_after_timeouts"] = True
                rec["not_run"] = len(todo) - n_run - 1
                complete = True
                break
        elif v == "C":
            rec["crashed"].append(pid)
        elif v == "K":
            rec["killed"].append(pid)
    complete = complete or n == len(todo)
    assert complete, f"record incomplete: no abort before position {n} of {len(todo)}"
    jd(rec, OUT)
    print(json.dumps({"mutant": K, "todo": len(todo), "positions": len(got), **{f: (len(v) if isinstance(v, list) else v) for f, v in rec.items()}}))
else:
    sys.exit(f"unknown mode {MODE}")
