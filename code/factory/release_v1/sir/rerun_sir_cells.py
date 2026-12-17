"""DATASET_TODO_v2 item 1, SIR and grep: re-run every crash and timeout cell with the 16 MB stdout cap and keep each
side's status and return code, so a side over the cap (SIGXFSZ, rc -25) is told apart from a real crash.

The released kill data of most SIR programs and of grep mutants k < 1564 was produced without the cap (README.md,
"Deviations"), where such a side crashed or timed out; see output_cap in docs/PACKAGE_SCHEMA_v1.md.
Runs inside dc_sqlite with the mounts of run_sir_prog.sh / run_grep.sh, and uses sir_pipeline.run() itself.
usage: rerun_sir_cells.py SIR_PIPELINE.py DIR OUT_DIR        env: K_SHARD=i/N, T_SIDE (2, as the kill phase), OUT_CAP
  OUT_DIR/<k>.json per mutant with crash or timeout cells: {"k", "id", "cells": {pid: {"stored", "a": [st, rc], "b": ...}}}
"""
import json
import os
import sys
import time

SP, DIR, OUT = (os.path.abspath(a) for a in sys.argv[1:4])
sys.argv = [SP, "kill", DIR]
src = open(SP).read()
g = {"__file__": SP, "__name__": "sir_pipeline"}
exec(compile(src[:src.rindex('{"build": build')], SP, "exec"), g)  # the module without its phase dispatch line
run, P = g["run"], {p["id"]: p for p in g["pairs"]()}
exe = os.path.join(DIR, "build", "mull", "prog_mull")
ids = {m["k"]: m["id"] for m in g["jl"](os.path.join(DIR, "mutants_all.json"))}
os.makedirs(OUT, exist_ok=True)
ks = sorted(int(f.split(".")[0]) for f in os.listdir(os.path.join(DIR, "mutants")))
i, n = map(int, os.environ.get("K_SHARD", "0/1").split("/"))
for k in ks[i::n]:
    o = os.path.join(OUT, f"{k}.json")
    rec = g["jl"](os.path.join(DIR, "mutants", f"{k}.json"))
    cells = [(p, "crash") for p in rec["crashed"]] + [(p, "timeout") for p in rec["timedout"]]
    if os.path.exists(o) or not cells:
        continue
    env = dict(os.environ)
    env[ids[k]] = "1"
    t0, res = time.time(), {}
    for pid, stored in cells:
        a, b = run(exe, P[pid]["a"], env), run(exe, P[pid]["b"], env)
        res[str(pid)] = {"stored": stored, "a": [a["st"], a["rc"]], "b": [b["st"], b["rc"]]}
    g["jd"]({"k": k, "id": ids[k], "out_cap": g["OUT_CAP"], "t_side": g["T_SIDE"], "cells": res}, o)
    g["log"]("k", k, len(cells), "cells", round(time.time() - t0, 1), "s")
g["log"]("shard done", i, n)
