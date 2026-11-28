"""Output size and time of both sides of chosen (mutant, pair) cells, stdout read into memory (no cap), long timeout.
usage: diag_size.py DIR K TRANSITION N TIMEOUT REF_PKG    (cells of mutant K whose reference->rebuilt transition is TRANSITION)"""
import json, os, subprocess, sys, time
DIR, K, TR, N, TO, REF = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
pairs = json.load(open(f"{DIR}/pairs.json")); idx = {p["id"]: i for i, p in enumerate(pairs)}; P = {p["id"]: p for p in pairs}
m = {x["mid"]: x for x in json.load(open(f"{REF}/mutants_all.json"))}[K]
mid = [x for x in json.load(open(f"{DIR}/mutants_all.json")) if x["k"] == K][0]["id"]
r = json.load(open(f"{DIR}/mutants/{K}.json"))
ks, cs, ts = set(m["kills"]), set(m["crashes"]), set(m["timedout"])
st = lambda i, k_, c_, t_: "killed" if i in k_ else "crash" if i in c_ else "timeout" if i in t_ else "survived"
ok, oc, ot = ({idx[x] for x in r[key]} for key in ("killed", "crashed", "timedout"))
cells = [pid for pid in r["reached"] if f"{st(idx[pid], ks, cs, ts)}->{st(idx[pid], ok, oc, ot)}" == TR][:N]
env = dict(os.environ, **{mid: "1"})
def run(side):
    s = side["stdin"]; sp = None if s is None else (os.path.join("/inputs", s.split(":", 1)[1]) if s.startswith("inputs:") else os.path.join(DIR, "fu", s.split(":", 1)[1]))
    t0 = time.time()
    with (open(sp, "rb") if sp else open(os.devnull, "rb")) as f:
        try:
            q = subprocess.run([f"{DIR}/build/mull/prog_mull", *side["args"]], stdin=f, capture_output=True, timeout=TO, env=env, cwd="/inputs")
            return f"{time.time() - t0:.2f}s rc={q.returncode} {len(q.stdout) / 2**20:.1f}MB"
        except subprocess.TimeoutExpired as e:
            return f">{TO}s timeout {len(e.stdout or b'') / 2**20:.1f}MB so far"
print(f"mutant {K} {mid.split(':')[0]} line {mid.split(':')[2]} cells {TR}: {len(cells)} shown")
for pid in cells:
    print(f"  pair {idx[pid]}: a {run(P[pid]['a'])} | b {run(P[pid]['b'])}", flush=True)
