"""Criterion 6a: do kill results repeat? Re-run a seeded sample of (mutant, pair) cells of one SIR program exactly as the
kill phase does (Mull binary, mutant activated by env var <id>=1, T_SIDE 2 s, stdout capped at 16 MB) and compare the
outcome (killed / survived / crash / timeout) with the stored kill record. Read-only on /w.
usage: kill_stability.py PROG_DIR EXE N   (tcas: /w/out/tcas_xie, args-only pairs, relation O_a == O_b)"""
import collections, json, os, random, resource, subprocess, sys, tempfile
sys.path.insert(0, "/w/scripts"); import sir_rel
DIR, EXE, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
TCAS = "tcas" in DIR
P = {p["id"]: p for p in json.load(open(f"{DIR}/pairs.json"))}
ms = {m["k"]: m for m in json.load(open(f"{DIR}/mutants_all.json"))}
cl = json.load(open(f"{DIR}/clean.json"))

def run(side, env):
    if TCAS:
        args, stdin = list(map(str, side)), None
    else:
        args, st = side["args"], side["stdin"]
        stdin = None if st is None else (os.path.join("/inputs", st.split(":", 1)[1]) if st.startswith("inputs:")
                                         else os.path.join(DIR, "fu", st.split(":", 1)[1]))
        if any(a.startswith("@F/") for a in args):
            args = [a.replace("@F/", os.path.join(DIR, "files") + "/") for a in args]
            env = dict(env, LC_ALL="C")
    try:
        with (open(stdin, "rb") if stdin else open(os.devnull, "rb")) as f, tempfile.TemporaryFile() as o:
            r = subprocess.run([EXE, *args], stdin=f, stdout=o, stderr=subprocess.DEVNULL, timeout=2, env=env,
                               cwd=None if TCAS else "/inputs",
                               preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (16 << 20, 16 << 20)))
            o.seek(0)
            LAST.append(r.returncode)
            return ("signal", None) if r.returncode < 0 else ("ok", o.read().decode("latin-1"))
    except subprocess.TimeoutExpired:
        return ("timeout", None)

LAST = []
MISS = []
def outcome(m, pid):
    env = dict(os.environ); env[m["id"]] = "1"
    (sa, oa), (sb, ob) = run(P[pid]["a"], env), run(P[pid]["b"], env)
    if "timeout" in (sa, sb): return "timeout"
    if "signal" in (sa, sb): return "crash"
    p = P[pid]
    held = (oa.strip() == ob.strip()) if TCAS else sir_rel.check(p["rel"], p["info"], oa, ob)
    return "survived" if held else "killed"

killed, surv = [], []
for f in sorted(os.listdir(f"{DIR}/mutants"), key=lambda x: int(x.split(".")[0])):
    k = int(f.split(".")[0]); r = json.load(open(f"{DIR}/mutants/{f}"))
    bad = set(r.get("crashed", [])) | set(r.get("timedout", []))
    killed += [(k, p) for p in r.get("killed", [])]
    surv += [(k, p) for p in r.get("reached", []) if p not in bad and p not in set(r.get("killed", []))]
rng = random.Random(2026)
res = collections.Counter()
for label, cells in (("killed", killed), ("survived", surv)):
    for k, pid in rng.sample(cells, min(N, len(cells))):
        LAST.clear(); o = outcome(ms[k], pid)
        res[f"{label}->{o}"] += 1
        if o != label:
            o2 = [outcome(ms[k], pid) for _ in range(3)]
            MISS.append({"k": k, "op": ms[k]["op"], "line": ms[k]["line"], "pair": pid, "stored": label, "rerun": o,
                         "rc": list(LAST), "rerun3x": o2})
print(json.dumps({"miss": MISS, "dir": DIR, "cells_killed": len(killed), "cells_survived": len(surv), "rerun": dict(res)}))
