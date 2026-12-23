#!/usr/bin/env python3
"""tcas (SIR v2.0) data pipeline with the large-tier toolchain (runs inside dc_sqlite: gcc 11.4 + gcovr 6.0 for
coverage, clang-15 + Mull 0.34 mull-ir-frontend-15 / mull-runner-15 with the artifact's /app/mull.yml for mutants).
Phases (resumable):  build | cov | list | clean | kill        dirs: SRC (tcas.c), OUT (pairs.json from gen_tcas_xie.py)
  cov   per pair and side: fresh .gcda, run the gcov build, gcovr --json -> counts (lines, branches, functions)
  list  every Mull mutant (mull-runner --dry-run), as mull_km.py does for the large subjects
  clean every pair twice on the Mull binary with no mutant active: keep pairs whose relation holds deterministically
  kill  every mutant x every clean pair whose a- or b-side executes the mutant's line: activate the mutant (env var
        named by its id = 1), run both sides; killed = relation O_b == O_a violated; crash (signal) / timeout kept apart
Usage: sir_tcas_pipeline.py PHASE SRC OUT
SMOKE_PAIRS=N (rebuild_check.sh --smoke): cov measures only the first N pairs, so kill runs only on those pairs."""
import json, os, re, shutil, sqlite3, subprocess, sys, tempfile, time

PHASE, SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
OUT = os.path.abspath(OUT)
B = os.path.join(OUT, "build")
T_SIDE = 5
MUTANT_ID = re.compile(r"^(\w+):(.+?):(\d+):(\d+):(\d+):(\d+)$")


def jl(p): return json.load(open(p))
def jd(o, p): json.dump(o, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)


def pairs(): return jl(os.path.join(OUT, "pairs.json"))


def build():
    for d in ("cov", "mull"):
        os.makedirs(os.path.join(B, d), exist_ok=True)
        shutil.copy(os.path.join(SRC, "tcas.c"), os.path.join(B, d, "tcas.c"))
    subprocess.run(["gcc", "--coverage", "-O0", "-std=gnu89", "-w", "tcas.c", "-o", "tcas_cov"], cwd=os.path.join(B, "cov"), check=True)
    env = dict(os.environ, MULL_CONFIG=os.environ.get("MULL_CFG", "/app/mull.yml"))
    subprocess.run(["clang-15", "-fpass-plugin=/usr/lib/mull-ir-frontend-15", "-g", "-grecord-command-line", "-O0", "-w",
                    "tcas.c", "-o", "tcas_mull"], cwd=os.path.join(B, "mull"), check=True, env=env, capture_output=True)
    log("built", os.listdir(os.path.join(B, "cov")), os.listdir(os.path.join(B, "mull")))


def run(exe, args, env=None):
    try:
        r = subprocess.run([exe, *map(str, args)], capture_output=True, timeout=T_SIDE, env=env)
        return {"out": r.stdout.decode(errors="replace").strip(), "rc": r.returncode, "st": "signal" if r.returncode < 0 else "ok"}
    except subprocess.TimeoutExpired:
        return {"out": None, "rc": None, "st": "timeout"}


def cov():
    d = os.path.join(B, "cov"); exe = os.path.join(d, "tcas_cov")
    outp = os.path.join(OUT, "cov.jsonl"); done = set()
    if os.path.exists(outp):
        done = {json.loads(l)["id"] for l in open(outp)}
    meta_p = os.path.join(OUT, "cov_meta.json"); meta = jl(meta_p) if os.path.exists(meta_p) else None
    f = open(outp, "a")
    lim = int(os.environ.get("SMOKE_PAIRS", "0"))  # smoke test: coverage (and so kills) of the first N pairs only
    for n, p in enumerate(pairs()[:lim] if lim else pairs()):
        if p["id"] in done: continue
        rec = {"id": p["id"]}
        for side in "ab":
            for g in os.listdir(d):
                if g.endswith(".gcda"): os.remove(os.path.join(d, g))
            run(exe, p[side])
            j = json.loads(subprocess.run(["gcovr", "-r", d, "--json", "-o", "-"], cwd=d, capture_output=True, check=True).stdout)
            fi = [x for x in j["files"] if x["file"].endswith("tcas.c")][0]
            struct = {"name": "tcas.c", "lines": [x["line_number"] for x in fi["lines"]],
                      "nb": [len(x["branches"]) for x in fi["lines"]], "flines": [x["lineno"] for x in fi["functions"]]}
            if meta is None: meta = [struct]; jd(meta, meta_p)
            assert struct == meta[0], "coverage structure changed"
            rec[side] = {"l": [x["count"] for x in fi["lines"]], "b": [b["count"] for x in fi["lines"] for b in x["branches"]],
                         "f": [x["execution_count"] for x in fi["functions"]]}
        f.write(json.dumps(rec) + "\n"); f.flush()
        if n % 500 == 0: log("cov", n)
    log("cov done")


def list_mutants():
    exe = os.path.join(B, "mull", "tcas_mull")
    with tempfile.TemporaryDirectory() as t:
        noop = os.path.join(t, "noop.sh"); open(noop, "w").write("#!/bin/sh\nexit 0\n"); os.chmod(noop, 0o755)
        subprocess.run(["mull-runner-15", exe, "--dry-run", f"--test-program={noop}", "--reporters", "SQLite",
                        "--report-dir", t, "--report-name", "population"], check=True, capture_output=True)
        con = sqlite3.connect(os.path.join(t, "population.sqlite"))
        ids = sorted({r[0] for r in con.execute("select mutant_id from mutant")})
    ms = []
    for i, mid in enumerate(ids):
        m = MUTANT_ID.match(mid)
        assert m, mid
        ms.append({"k": i, "id": mid, "op": m.group(1), "file": os.path.basename(m.group(2)), "line": int(m.group(3)), "col": int(m.group(4))})
    jd(ms, os.path.join(OUT, "mutants_all.json"))
    log("mutants", len(ms))


def clean():
    exe = os.path.join(B, "mull", "tcas_mull"); res = {}
    for p in pairs():
        r1 = [run(exe, p["a"]), run(exe, p["b"])]; r2 = [run(exe, p["a"]), run(exe, p["b"])]
        holds = r1[0]["out"] == r1[1]["out"]
        det = [x["out"] for x in r1] == [x["out"] for x in r2] and all(x["st"] == "ok" for x in r1 + r2)
        res[p["id"]] = {"status": "pass" if holds and det else ("fail" if det else "nondet_or_status"), "o_a": r1[0]["out"], "o_b": r1[1]["out"]}
    jd(res, os.path.join(OUT, "clean.json"))
    from collections import Counter; log("clean", Counter(v["status"] for v in res.values()))


def kill():
    exe = os.path.join(B, "mull", "tcas_mull")
    meta = jl(os.path.join(OUT, "cov_meta.json"))[0]; lines = meta["lines"]
    cl = jl(os.path.join(OUT, "clean.json"))
    reach = {}
    for l in open(os.path.join(OUT, "cov.jsonl")):
        r = json.loads(l)
        if cl[r["id"]]["status"] != "pass": continue
        cov = {lines[i] for side in "ab" for i, c in enumerate(r[side]["l"]) if c > 0}
        for ln in cov: reach.setdefault(ln, []).append(r["id"])
    P = {p["id"]: p for p in pairs()}
    md = os.path.join(OUT, "mutants"); os.makedirs(md, exist_ok=True)
    ms = jl(os.path.join(OUT, "mutants_all.json"))
    for m in ms:
        f = os.path.join(md, f"{m['k']}.json")
        if os.path.exists(f): continue
        env = dict(os.environ); env[m["id"]] = "1"
        rec = {"reached": [], "killed": [], "crashed": [], "timedout": []}
        for pid in reach.get(m["line"], []):
            a, b = run(exe, P[pid]["a"], env), run(exe, P[pid]["b"], env)
            rec["reached"].append(pid)
            if "timeout" in (a["st"], b["st"]): rec["timedout"].append(pid)
            elif "signal" in (a["st"], b["st"]): rec["crashed"].append(pid)
            elif a["out"] != b["out"]: rec["killed"].append(pid)
        jd(rec, f)
        if m["k"] % 25 == 0: log("kill", m["k"], "/", len(ms), "reached", len(rec["reached"]), "killed", len(rec["killed"]))
    log("kill done")


def faults():
    """SIR seeded faults (/vers/v<N>/tcas.c): each faulty version built like the clean baseline (clang-15 -O0, no Mull
    plugin), every valid pair run on it; killed = O_b != O_a. "orig" (built the same way from SRC) is the control."""
    cl = jl(os.path.join(OUT, "clean.json"))
    P = [p for p in pairs() if cl[p["id"]]["status"] == "pass"]
    fd = os.path.join(OUT, "faults"); os.makedirs(fd, exist_ok=True)
    vers = sorted((v for v in os.listdir("/vers") if re.fullmatch(r"v\d+", v)), key=lambda v: int(v[1:]))
    for name, src in [("orig", SRC)] + [(v, os.path.join("/vers", v)) for v in vers]:
        f = os.path.join(fd, f"{name}.json")
        if os.path.exists(f): continue
        bd = os.path.join(B, "faults", name); shutil.rmtree(bd, ignore_errors=True); os.makedirs(bd)
        shutil.copy(os.path.join(src, "tcas.c"), os.path.join(bd, "tcas.c"))
        r = subprocess.run(["clang-15", "-O0", "-w", "tcas.c", "-o", "prog"], cwd=bd, capture_output=True)
        rec = {"version": name, "built": r.returncode == 0, "pairs": len(P), "killed": [], "crashed": [], "timedout": []}
        exe = os.path.join(bd, "prog")
        for p in P if rec["built"] else []:
            a, b = run(exe, p["a"]), run(exe, p["b"])
            if "timeout" in (a["st"], b["st"]): rec["timedout"].append(p["id"])
            elif "signal" in (a["st"], b["st"]): rec["crashed"].append(p["id"])
            elif a["out"] != b["out"]: rec["killed"].append(p["id"])
        jd(rec, f)
        log("fault", name, "built", rec["built"], "killed", len(rec["killed"]), "crashed", len(rec["crashed"]),
            "timedout", len(rec["timedout"]), "of", len(P))
        if name == "orig":
            assert not (rec["killed"] or rec["crashed"] or rec["timedout"]), "control build disagrees with the clean baseline"
    log("faults done")


{"build": build, "cov": cov, "list": list_mutants, "clean": clean, "kill": kill, "faults": faults}[PHASE]()
