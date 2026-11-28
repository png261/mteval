"""Re-run the cells (mutant x pair) whose verdict differs between the reference package and our raw run, in two modes:
file = current sir_pipeline.run (stdout to a 16 MB-capped file), pipe = stdout read into memory, no cap (the runner
before 27/11 as the README describes it). Runs inside the pipeline image, cwd /inputs, same env as run_sir_prog.sh.
usage: diag_cells.py DIR REF_PKG K1,K2,... MAX_CELLS T_SIDE REPEAT OUT_JSON"""
import json, os, resource, subprocess, sys, tempfile
sys.path.insert(0, "/w/scripts")
import sir_rel
DIR, REF, KS, MAXC, TS, REP, OUT = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")], int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
pairs = json.load(open(f"{DIR}/pairs.json")); pid2i = {p["id"]: i for i, p in enumerate(pairs)}; P = {p["id"]: p for p in pairs}
ref = {m["mid"]: m for m in json.load(open(f"{REF}/mutants_all.json"))}
mall = {m["k"]: m for m in json.load(open(f"{DIR}/mutants_all.json"))}
exe = f"{DIR}/build/mull/prog_mull"; CAP = 16 << 20


def stdin_path(s):
    if s is None:
        return None
    kind, p = s.split(":", 1)
    return os.path.join("/inputs", p) if kind == "inputs" else os.path.join(DIR, "fu", p)


def run(side, env, mode):
    sp = stdin_path(side["stdin"])
    with (open(sp, "rb") if sp else open(os.devnull, "rb")) as f:
        try:
            if mode == "file":
                with tempfile.TemporaryFile() as o:
                    r = subprocess.run([exe, *side["args"]], stdin=f, stdout=o, stderr=subprocess.DEVNULL, timeout=TS, env=env, cwd="/inputs",
                                       preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (CAP, CAP)))
                    o.seek(0); out = o.read()
            else:
                r = subprocess.run([exe, *side["args"]], stdin=f, capture_output=True, timeout=TS, env=env, cwd="/inputs")
                out = r.stdout
            return ("signal" if r.returncode < 0 else "ok", out.decode("latin-1") if r.returncode >= 0 else None, len(out))
        except subprocess.TimeoutExpired:
            return ("timeout", None, None)


def verdict(p, a, b):
    if "timeout" in (a[0], b[0]):
        return "timeout"
    if "signal" in (a[0], b[0]):
        return "crash"
    return "survived" if sir_rel.check(p["rel"], p["info"], a[1], b[1]) else "killed"


def ref_status(m, i):
    return "killed" if i in set(m["kills"]) else "crash" if i in set(m["crashes"]) else "timeout" if i in set(m["timedout"]) else "survived"


def our_status(r, pid):
    return "killed" if pid in r["killed"] else "crash" if pid in r["crashed"] else "timeout" if pid in r["timedout"] else "survived"


res = []
for k in KS:
    r = json.load(open(f"{DIR}/mutants/{k}.json")); m = ref[k]
    if m.get("aborted_after_timeouts"):  # the reference did not run every pair: its "survived" is unknown
        cells = [pid for pid in r["reached"] if ref_status(m, pid2i[pid]) != "survived" and ref_status(m, pid2i[pid]) != our_status(r, pid)]
    else:
        cells = [pid for pid in r["reached"] if ref_status(m, pid2i[pid]) != our_status(r, pid)]
    env = dict(os.environ, **{mall[k]["id"]: "1"})
    for pid in cells[:MAXC]:
        p = P[pid]
        rec = {"k": k, "op": mall[k]["op"], "line": mall[k]["line"], "pair": pid2i[pid], "ref": ref_status(m, pid2i[pid]), "ours": our_status(r, pid)}
        for mode in ("file", "pipe"):
            rec[mode] = [verdict(p, run(p["a"], env, mode), run(p["b"], env, mode)) for _ in range(REP)]
        f, q = set(rec["file"]), set(rec["pipe"])
        rec["class"] = ("flaky" if len(f) > 1 or len(q) > 1 else
                        "stdout_cap" if f == {rec["ours"]} and q == {rec["ref"]} else
                        "same_as_ref_now" if f == {rec["ref"]} else
                        "machine_or_env" if f == q == {rec["ours"]} else "other")
        res.append(rec)
        print(json.dumps(rec), flush=True)
json.dump(res, open(OUT, "w"), indent=1)
from collections import Counter
print("SUMMARY", json.dumps(Counter(x["class"] for x in res)), "mutants", len({x["k"] for x in res}), "cells", len(res))
