"""Re-run one mutant of a SIR pipeline dir on chosen pairs, several times, with a long timeout, and report time, status,
output size and the MR verdict. Mode "file": stdout to a capped file (current sir_pipeline.run); "pipe": stdout read into
memory (the pre-27/11 runner, as the README describes it). Runs inside the pipeline image, cwd /inputs.
usage: diag_mutant.py DIR PKG K PAIR_IDS(comma) REPEATS TIMEOUT MODE"""
import json, os, resource, subprocess, sys, tempfile, time
DIR, PKG, K, IDS, REP, TO, MODE = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), float(sys.argv[6]), sys.argv[7]
sys.path.insert(0, "/w/scripts")
import sir_rel
P = {p["id"]: p for p in json.load(open(f"{DIR}/pairs.json"))}
name = {p["id"]: p["name"] for p in json.load(open(f"{PKG}/pairs.json"))}
m = [x for x in json.load(open(f"{DIR}/mutants_all.json")) if x["k"] == K][0]
exe = f"{DIR}/build/mull/prog_mull"
env = dict(os.environ, **{m["id"]: "1"})
CAP = 16 << 20


def run(side):
    s = side["stdin"]
    sp = None if s is None else (os.path.join("/inputs", s.split(":", 1)[1]) if s.startswith("inputs:") else os.path.join(DIR, "fu", s.split(":", 1)[1]))
    t0 = time.time()
    with (open(sp, "rb") if sp else open(os.devnull, "rb")) as f:
        try:
            if MODE == "file":
                with tempfile.TemporaryFile() as o:
                    r = subprocess.run([exe, *side["args"]], stdin=f, stdout=o, stderr=subprocess.DEVNULL, timeout=TO, env=env, cwd="/inputs",
                                       preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (CAP, CAP)))
                    o.seek(0); out = o.read()
            else:
                r = subprocess.run([exe, *side["args"]], stdin=f, capture_output=True, timeout=TO, env=env, cwd="/inputs")
                out = r.stdout
            return {"t": round(time.time() - t0, 2), "rc": r.returncode, "bytes": len(out), "out": out.decode("latin-1") if r.returncode >= 0 else None}
        except subprocess.TimeoutExpired:
            return {"t": round(time.time() - t0, 2), "rc": "timeout", "bytes": None, "out": None}


print("mutant", K, m["id"], "mode", MODE, "timeout", TO)
for pid in [int(x) for x in IDS.split(",")]:
    p = P[name[pid]]
    for rep in range(REP):
        a, b = run(p["a"]), run(p["b"])
        if "timeout" in (a["rc"], b["rc"]): v = "timeout"
        elif a["rc"] < 0 or b["rc"] < 0: v = "crash"
        else: v = "survived" if sir_rel.check(p["rel"], p["info"], a["out"], b["out"]) else "killed"
        print(f"pair {pid} ({name[pid]}) run {rep}: a t={a['t']}s rc={a['rc']} bytes={a['bytes']} | b t={b['t']}s rc={b['rc']} bytes={b['bytes']} -> {v}", flush=True)
