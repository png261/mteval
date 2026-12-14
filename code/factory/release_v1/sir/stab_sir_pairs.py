"""DATASET_TODO_v2 item 15, SIR and grep: run N valid pairs (seed 2026) R times on the original program and count the
pairs whose result changes between runs (output, status of a side, or the MR verdict).

Runs inside dc_sqlite with the mounts of run_sir_prog.sh / run_grep.sh and uses sir_pipeline.run() itself, as the clean
phase does (prog_mull with no mutant enabled is the original program).
usage: stab_sir_pairs.py SIR_PIPELINE.py DIR OUT.json [N=200] [R=5]      env: T_SIDE (2, as the clean phase), OUT_CAP
"""
import hashlib
import os
import random
import sys

SP, DIR, OUT = (os.path.abspath(a) for a in sys.argv[1:4])
N, R = (int(a) for a in (sys.argv[4:6] + ["200", "5"][len(sys.argv[4:6]):]))
sys.argv = [SP, "clean", DIR]
src = open(SP).read()
g = {"__file__": SP, "__name__": "sir_pipeline"}
exec(compile(src[:src.rindex('{"build": build')], SP, "exec"), g)  # the module without its phase dispatch line
run, rel = g["run"], g["sir_rel"]
exe = os.path.join(DIR, "build", "mull", "prog_mull")
cl = g["jl"](os.path.join(DIR, "clean.json"))
P = [p for p in g["pairs"]() if cl[str(p["id"])]["status"] == "pass"]
sample = sorted(random.Random(2026).sample(P, min(N, len(P))), key=lambda p: p["id"])


def h(b):
    return hashlib.md5(b if isinstance(b, bytes) else str(b).encode()).hexdigest()[:12]


res = {}
for p in sample:
    runs = []
    for _ in range(R):
        a, b = run(exe, p["a"]), run(exe, p["b"])
        runs.append([a["st"], b["st"], h(a["out"]), h(b["out"]), bool(rel.check(p["rel"], p["info"], a["out"], b["out"]))])
    res[str(p["id"])] = {"stable": all(r == runs[0] for r in runs), "holds": [r[4] for r in runs],
                         "runs": runs if any(r != runs[0] for r in runs) else runs[:1]}
unstable = sorted(k for k, v in res.items() if not v["stable"])
g["jd"]({"dir": DIR, "valid_pairs": len(P), "sampled": len(sample), "repeat": R, "seed": 2026, "t_side": g["T_SIDE"],
         "out_cap": g["OUT_CAP"], "unstable": unstable, "pairs": res}, OUT)
g["log"]("stab", os.path.basename(DIR), len(sample), "pairs x", R, "unstable", len(unstable))
