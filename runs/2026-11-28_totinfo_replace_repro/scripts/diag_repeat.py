"""Repeat cells many times and count verdicts. TARGET = mutant number k (Mull binary + env var) or a seeded fault
version vN (DIR/build/faults/vN/prog). Both runner modes: file (current: capped file) and pipe (old: in memory).
usage: diag_repeat.py DIR TARGET PAIR_IDX(comma) N T_SIDE"""
import json, os, resource, subprocess, sys, tempfile
from collections import Counter
sys.path.insert(0, "/w/scripts")
import sir_rel
DIR, TG, IDS, N, TS = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")], int(sys.argv[4]), float(sys.argv[5])
pairs = json.load(open(f"{DIR}/pairs.json"))
if TG.startswith("v"):
    exe, env = f"{DIR}/build/faults/{TG}/prog", dict(os.environ)
else:
    exe = f"{DIR}/build/mull/prog_mull"
    env = dict(os.environ, **{[m for m in json.load(open(f"{DIR}/mutants_all.json")) if m["k"] == int(TG)][0]["id"]: "1"})
def run(side, mode):
    s = side["stdin"]; sp = None if s is None else (os.path.join("/inputs", s.split(":", 1)[1]) if s.startswith("inputs:") else os.path.join(DIR, "fu", s.split(":", 1)[1]))
    with (open(sp, "rb") if sp else open(os.devnull, "rb")) as f:
        try:
            if mode == "file":
                with tempfile.TemporaryFile() as o:
                    r = subprocess.run([exe, *side["args"]], stdin=f, stdout=o, stderr=subprocess.DEVNULL, timeout=TS, env=env, cwd="/inputs",
                                       preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (16 << 20, 16 << 20)))
                    o.seek(0); out = o.read()
            else:
                r = subprocess.run([exe, *side["args"]], stdin=f, capture_output=True, timeout=TS, env=env, cwd="/inputs"); out = r.stdout
            return ("signal" if r.returncode < 0 else "ok", out.decode("latin-1"))
        except subprocess.TimeoutExpired:
            return ("timeout", None)
for i in IDS:
    p = pairs[i]
    for mode in ("file", "pipe"):
        c = Counter()
        for _ in range(N):
            a, b = run(p["a"], mode), run(p["b"], mode)
            c["timeout" if "timeout" in (a[0], b[0]) else "crash" if "signal" in (a[0], b[0]) else
              "survived" if sir_rel.check(p["rel"], p["info"], a[1], b[1]) else "killed"] += 1
        print(f"{TG} pair {i} {mode}: {dict(c)}", flush=True)
