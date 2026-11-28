"""print_tokens: why some mutants that the Zenodo package stopped after 50 timeouts run for hours with the current code.
For each mutant, run the first K pairs of its Zenodo-run "reached" list (the teammate run of 27/11) the two ways the
pipeline has run a side: "new" = sir_pipeline.py @17054f6 (stdout to a file capped at 16 MB with RLIMIT_FSIZE, so a side
that writes more gets SIGXFSZ = crash) and "old" = the runner of the teammate bundle (stdout read into memory, no cap).
Records status, run time and output size of every side.
usage (inside dc_sqlite, as the pipeline): diag_outcap.py PAIRS_DIR TEAMMATE_MUTANTS_DIR K OUT_JSON MUTANT...  (T_SIDE env)"""
import json
import os
import resource
import subprocess
import sys
import tempfile
import time

DIR, TM, K, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
KS = [int(x) for x in sys.argv[5:]]
T_SIDE = float(os.environ.get("T_SIDE", "2"))
OUT_CAP = 16 << 20
INP = "/inputs"
EXE = os.path.join(DIR, "build", "mull", "prog_mull")
pairs = {p["id"]: p for p in json.load(open(os.path.join(DIR, "pairs.json")))}
mutants = {m["k"]: m for m in json.load(open(os.path.join(DIR, "mutants_all.json")))}


def stdin_path(side):
    s = side["stdin"]
    return None if s is None else (os.path.join(INP, s.split(":", 1)[1]) if s.startswith("inputs:") else os.path.join(DIR, "fu", s.split(":", 1)[1]))


def run_new(side, env):
    sp = stdin_path(side)
    t = time.time()
    try:
        with (open(sp, "rb") if sp else open(os.devnull, "rb")) as f, tempfile.TemporaryFile() as o:
            r = subprocess.run([EXE, *side["args"]], stdin=f, stdout=o, stderr=subprocess.DEVNULL, timeout=T_SIDE, env=env, cwd=INP,
                               preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (OUT_CAP, OUT_CAP)))
            size = o.seek(0, 2)
        return {"st": "signal" if r.returncode < 0 else "ok", "rc": r.returncode, "s": round(time.time() - t, 3), "out_bytes": size}
    except subprocess.TimeoutExpired:
        return {"st": "timeout", "s": round(time.time() - t, 3)}


def run_old(side, env):
    sp = stdin_path(side)
    t = time.time()
    try:
        with (open(sp, "rb") if sp else open(os.devnull, "rb")) as f:
            r = subprocess.run([EXE, *side["args"]], stdin=f, capture_output=True, timeout=T_SIDE, env=env, cwd=INP)
        return {"st": "signal" if r.returncode < 0 else "ok", "rc": r.returncode, "s": round(time.time() - t, 3), "out_bytes": len(r.stdout)}
    except subprocess.TimeoutExpired as e:
        return {"st": "timeout", "s": round(time.time() - t, 3), "out_bytes_at_timeout": len(e.stdout or b"")}


res = {"T_SIDE": T_SIDE, "OUT_CAP": OUT_CAP, "K": K, "mutants": {}}
for k in KS:
    m = mutants[k]
    tm = json.load(open(os.path.join(TM, f"{k}.json")))
    env = dict(os.environ, **{m["id"]: "1"})
    rows = []
    for pid in tm["reached"][:K]:
        p = pairs[pid]
        rows.append({"pair": pid, "new": [run_new(p[s], env) for s in "ab"], "old": [run_old(p[s], env) for s in "ab"]})
    res["mutants"][str(k)] = {"op": m["op"], "line": m["line"], "zenodo_run": {f: (len(v) if isinstance(v, list) else v) for f, v in tm.items()},
                              "pairs": rows}
    print(time.strftime("%H:%M:%S"), k, m["op"], m["line"], [(r["new"][0]["st"], r["new"][0]["s"], r["old"][0]["st"]) for r in rows], flush=True)
json.dump(res, open(OUT, "w"), indent=1)
