#!/usr/bin/env python3
"""SIR Siemens program data pipeline with the large-tier toolchain (inside dc_sqlite: gcc 11.4 + gcovr 6.0 coverage;
clang-15 + Mull 0.34 mull-ir-frontend-15 / mull-runner-15 mutants, mutator set from $MULL_CFG).
Mounts: /src (SIR source.orig, ro), /inputs (SIR inputs, ro, = cwd of every run), DIR (pairs.json + fu/ from
sir_gen.py; outputs are written there).  Phases (resumable): build | cov | list | clean | kill
  cov   per pair and side: fresh .gcda, run the gcov build, gcovr --json -> counts (lines, branches, functions)
  list  every Mull mutant (mull-runner --dry-run), as mull_km.py does for the large subjects
  clean every pair twice on the Mull binary with no mutant active; keep pairs whose MR relation holds deterministically
  kill  every mutant x every clean pair whose a- or b-side executes the mutant's line: activate the mutant (env var
        named by its id = 1), run both sides; killed = the MR's output relation (sir_rel.check) is violated;
        crash (signal) / timeout kept apart; a side writing more than OUT_CAP bytes to stdout gets SIGXFSZ (= crash)
Usage: sir_pipeline.py PHASE DIR      env: EXTRA_CFLAGS, MULL_CFG, T_SIDE, MAX_TO, OUT_CAP, SAMPLE_N, SAMPLE_SEED, K_SHARD"""
import json, os, re, resource, shutil, sqlite3, subprocess, sys, tempfile, time
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sir_rel

PHASE, DIR = sys.argv[1], os.path.abspath(sys.argv[2])
SRC, INP = "/src", "/inputs"
B = os.path.join(DIR, "build")
T_SIDE = float(os.environ.get("T_SIDE", "5"))  # seconds per run (small/medium tier: 2, programs run in ms)
MAX_TO = int(os.environ.get("MAX_TO", "0"))     # stop a mutant after this many timed-out pairs (0 = never)
COUNT_MAX = 10 ** 9  # see cov(): larger gcov counts come from overwritten counters
OUT_CAP = 16 << 20  # stdout goes to a file capped here (largest SIR input 380 KB): grep k2947 (fwrite len lim+beg) dumped memory into a pipe -> OOM
# OUT_CAP=0 restores the runner used before 27/11/2026 06:15 (stdout read into memory, no cap). The released kill data of
# most SIR programs was produced that way (list in code/factory/release_v1/README.md); set OUT_CAP=0 to reproduce it.
OUT_CAP = int(os.environ.get("OUT_CAP", OUT_CAP))
XFLAGS = os.environ.get("EXTRA_CFLAGS", "").split()
MUTANT_ID = re.compile(r"^(\w+):(.+?):(\d+):(\d+):(\d+):(\d+)$")


def jl(p): return json.load(open(p))
def jd(o, p): json.dump(o, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def pairs(): return jl(os.path.join(DIR, "pairs.json"))


def csrcs(d): return sorted(f for f in os.listdir(d) if f.endswith(".c"))


def build():
    for d in ("cov", "mull"):
        os.makedirs(os.path.join(B, d), exist_ok=True)
        for f in os.listdir(SRC):
            if f.endswith((".c", ".h")):
                shutil.copy(os.path.join(SRC, f), os.path.join(B, d, f))
    cd = os.path.join(B, "cov")
    subprocess.run(["gcc", "--coverage", "-O0", "-std=gnu89", "-w", *XFLAGS, *csrcs(cd), "-o", "prog_cov", "-lm"], cwd=cd, check=True)
    md = os.path.join(B, "mull")
    env = dict(os.environ, MULL_CONFIG=os.environ.get("MULL_CFG", "/app/mull.yml"))
    subprocess.run(["clang-15", "-fpass-plugin=/usr/lib/mull-ir-frontend-15", "-g", "-grecord-command-line", "-O0", "-std=gnu89", "-w", "-Wno-error=return-type",
                    *XFLAGS, *csrcs(md), "-o", "prog_mull", "-lm"], cwd=md, check=True, env=env, capture_output=True)
    log("built", sorted(os.listdir(cd)), sorted(os.listdir(md)))


def stdin_path(s):
    if s is None:
        return None
    kind, p = s.split(":", 1)
    return os.path.join(INP, p) if kind == "inputs" else os.path.join(DIR, "fu", p)


def run(exe, side, env=None):
    sp = stdin_path(side["stdin"])
    args = side["args"]
    if any(a.startswith("@F/") for a in args):  # grep: input files copied by grep_gen.py into DIR/files; C locale
        args = [a.replace("@F/", os.path.join(DIR, "files") + "/") for a in args]
        env = dict(env or os.environ, LC_ALL="C")
    try:
        if not OUT_CAP:  # pre-27/11 runner: stdout into memory, no size limit
            with (open(sp, "rb") if sp else open(os.devnull, "rb")) as f:
                r = subprocess.run([exe, *args], stdin=f, capture_output=True, timeout=T_SIDE, env=env, cwd=INP)
            return {"out": r.stdout.decode("latin-1"), "rc": r.returncode, "st": "signal" if r.returncode < 0 else "ok"}
        with (open(sp, "rb") if sp else open(os.devnull, "rb")) as f, tempfile.TemporaryFile() as o:
            r = subprocess.run([exe, *args], stdin=f, stdout=o, stderr=subprocess.DEVNULL, timeout=T_SIDE, env=env, cwd=INP,
                               preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (OUT_CAP, OUT_CAP)))
            o.seek(0)
            out = o.read() if r.returncode >= 0 else b""  # a signalled side counts as a crash; its output is never compared
        return {"out": out.decode("latin-1"), "rc": r.returncode, "st": "signal" if r.returncode < 0 else "ok"}
    except subprocess.TimeoutExpired:
        return {"out": None, "rc": None, "st": "timeout"}


def cov():
    d = os.path.join(B, "cov"); exe = os.path.join(d, "prog_cov")
    outp = os.path.join(DIR, "cov.jsonl"); done = set()
    if os.path.exists(outp):
        done = {json.loads(l)["id"] for l in open(outp)}
    meta_p = os.path.join(DIR, "cov_meta.json"); meta = jl(meta_p) if os.path.exists(meta_p) else None
    f = open(outp, "a")
    for n, p in enumerate(pairs()):
        if p["id"] in done:
            continue
        rec = {"id": p["id"]}
        for side in "ab":
            for g in os.listdir(d):
                if g.endswith(".gcda"):
                    os.remove(os.path.join(d, g))
            run(exe, p[side])
            g = subprocess.run(["gcovr", "-r", d, "--json", "-o", "-"], cwd=d, capture_output=True)
            if g.returncode:
                # print_tokens2 xie_mr3 follow-ups with long comment lines overwrite the gcov counters (same garbage on
                # every run): gcovr stops on a negative count. The side is recorded empty and the pair made invalid.
                assert meta is not None and b"NegativeHits" in g.stderr, g.stderr.decode()[-500:]
                rec.setdefault("cov_corrupt", []).append(side)
                rec[side] = [{"l": [0] * len(m["lines"]), "b": [0] * sum(m["nb"]), "f": [0] * len(m["flines"])} for m in meta]
                continue
            j = json.loads(g.stdout)
            files = sorted(j["files"], key=lambda x: x["file"])
            struct = [{"name": os.path.basename(x["file"]), "lines": [y["line_number"] for y in x["lines"]],
                       "nb": [len(y["branches"]) for y in x["lines"]], "flines": [y["lineno"] for y in x["functions"]]} for x in files]
            if meta is None:
                meta = struct
                jd(meta, meta_p)
            assert struct == meta, "coverage structure changed"
            rec[side] = [{"l": [y["count"] for y in x["lines"]], "b": [b["count"] for y in x["lines"] for b in y["branches"]],
                          "f": [y["execution_count"] for y in x["functions"]]} for x in files]
            # Overwritten counters that stay positive pass gcovr silently. The largest real count of any SIR program
            # is ~3e5 (grep); a count above COUNT_MAX is garbage, so the side is treated like a gcovr failure.
            if any(c > COUNT_MAX for fc in rec[side] for c in fc["l"] + fc["b"] + fc["f"]):
                rec.setdefault("cov_corrupt", []).append(side)
                rec[side] = [{k: [0] * len(v) for k, v in fc.items()} for fc in rec[side]]
        f.write(json.dumps(rec) + "\n")
        f.flush()
        if n % 1000 == 0:
            log("cov", n)
    log("cov done")


def list_mutants():
    exe = os.path.join(B, "mull", "prog_mull")
    with tempfile.TemporaryDirectory() as t:
        noop = os.path.join(t, "noop.sh")
        open(noop, "w").write("#!/bin/sh\nexit 0\n")
        os.chmod(noop, 0o755)
        subprocess.run(["mull-runner-15", exe, "--dry-run", f"--test-program={noop}", "--reporters", "SQLite",
                        "--report-dir", t, "--report-name", "population"], check=True, capture_output=True)
        con = sqlite3.connect(os.path.join(t, "population.sqlite"))
        ids = sorted({r[0] for r in con.execute("select mutant_id from mutant")})
    ms = []
    for i, mid in enumerate(ids):
        m = MUTANT_ID.match(mid)
        assert m, mid
        ms.append({"k": i, "id": mid, "op": m.group(1), "file": os.path.basename(m.group(2)), "line": int(m.group(3)), "col": int(m.group(4))})
    jd(ms, os.path.join(DIR, "mutants_all.json"))
    log("mutants", len(ms), Counter(x["op"] for x in ms).most_common(6))


def clean():
    exe = os.path.join(B, "mull", "prog_mull"); res = {}
    corrupt = {r["id"] for r in map(json.loads, open(os.path.join(DIR, "cov.jsonl"))) if r.get("cov_corrupt")}
    for p in pairs():
        if p["id"] in corrupt:  # coverage of a side is garbage (see cov): not a valid pair
            res[p["id"]] = {"status": "cov_corrupt"}
            continue
        r1 = [run(exe, p["a"]), run(exe, p["b"])]
        r2 = [run(exe, p["a"]), run(exe, p["b"])]
        holds = sir_rel.check(p["rel"], p["info"], r1[0]["out"], r1[1]["out"])
        det = [x["out"] for x in r1] == [x["out"] for x in r2] and all(x["st"] == "ok" for x in r1 + r2)
        res[p["id"]] = {"status": "pass" if holds and det else ("fail" if det else "nondet_or_status")}
    jd(res, os.path.join(DIR, "clean.json"))
    log("clean", Counter(v["status"] for v in res.values()))


def kill():
    exe = os.path.join(B, "mull", "prog_mull")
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
    P = {p["id"]: p for p in pairs()}
    md = os.path.join(DIR, "mutants")
    os.makedirs(md, exist_ok=True)
    ms = jl(os.path.join(DIR, "mutants_all.json"))
    n_s = int(os.environ.get("SAMPLE_N", "0"))  # as the large tier: uniform sample of N mutants on lines the pool covers
    if n_s:
        import random
        sp = os.path.join(DIR, "sample.json")
        if os.path.exists(sp):
            keep = set(jl(sp)["sample"])
        else:
            cov_m = [m["k"] for m in ms if (m["file"], m["line"]) in reach]
            seed = int(os.environ.get("SAMPLE_SEED", "2026"))
            keep = set(random.Random(seed).sample(cov_m, min(n_s, len(cov_m))))
            jd({"population": len(ms), "on_covered_lines": len(cov_m), "n": len(keep), "seed": seed,
                "sample": sorted(keep)}, sp)
        ms = [m for m in ms if m["k"] in keep]
        log("sample", len(ms))
    shard = os.environ.get("K_SHARD")  # "i/N": run every N-th mutant only, to split the kill phase over N containers.
    if shard:                          # Each mutant's record does not depend on the others, so the records are the same.
        i, n = map(int, shard.split("/"))
        ms = ms[i::n]
        log("shard", shard, len(ms))
    for m in ms:
        f = os.path.join(md, f"{m['k']}.json")
        if os.path.exists(f):
            continue
        env = dict(os.environ)
        env[m["id"]] = "1"
        rec = {"reached": [], "killed": [], "crashed": [], "timedout": []}
        pending = reach.get((m["file"], m["line"]), [])
        for n_run, pid in enumerate(pending):
            p = P[pid]
            a, b = run(exe, p["a"], env), run(exe, p["b"], env)
            rec["reached"].append(pid)
            if "timeout" in (a["st"], b["st"]):
                rec["timedout"].append(pid)
                if MAX_TO and len(rec["timedout"]) >= MAX_TO:  # hanging mutant: stop, count as not killed (as the
                    rec["aborted_after_timeouts"] = True        # large tier's "unfinished" mutants)
                    rec["not_run"] = len(pending) - n_run - 1
                    break
            elif "signal" in (a["st"], b["st"]):
                rec["crashed"].append(pid)
            elif not sir_rel.check(p["rel"], p["info"], a["out"], b["out"]):
                rec["killed"].append(pid)
        jd(rec, f)
        if m["k"] % 25 == 0:
            log("kill", m["k"], "/", len(ms), "reached", len(rec["reached"]), "killed", len(rec["killed"]))
    log("kill done")


def faults():
    """SIR seeded faults: build every faulty version with the compiler of the clean baseline (clang-15 -O0, no Mull
    plugin) and run every valid pair on it; killed = the MR relation is violated. Versions: /vers/v<N>/ (SIR
    versions.alt/versions.orig), or, with FAULT_SEEDS=<FaultSeeds.h> (grep), one build of /src per macro it lists.
    "orig" (built the same way from /src) is the control: it must kill no valid pair."""
    cl = jl(os.path.join(DIR, "clean.json"))
    P = [p for p in pairs() if cl[p["id"]]["status"] == "pass"]
    fd = os.path.join(DIR, "faults")
    os.makedirs(fd, exist_ok=True)
    seeds = os.environ.get("FAULT_SEEDS")
    if seeds:
        vers = [(m, SRC, [f"-D{m}"]) for m in re.findall(r"#define\s+(\w+)", open(seeds).read())]
    else:
        vers = [(v, os.path.join("/vers", v), []) for v in sorted((v for v in os.listdir("/vers") if re.fullmatch(r"v\d+", v)),
                                                                   key=lambda v: int(v[1:]))]  # versions.orig also holds CONTENTS=ORIG
    for name, src, defs in [("orig", SRC, [])] + vers:
        f = os.path.join(fd, f"{name}.json")
        if os.path.exists(f):
            continue
        bd = os.path.join(B, "faults", name)
        shutil.rmtree(bd, ignore_errors=True)
        os.makedirs(bd)
        for x in os.listdir(src):
            if x.endswith((".c", ".h")):
                shutil.copy(os.path.join(src, x), os.path.join(bd, x))
        r = subprocess.run(["clang-15", "-O0", "-std=gnu89", "-w", "-Wno-error=return-type", *XFLAGS, *defs, *csrcs(bd),
                            "-o", "prog", "-lm"], cwd=bd, capture_output=True)
        rec = {"version": name, "defines": defs, "built": r.returncode == 0, "pairs": len(P),
               "killed": [], "crashed": [], "timedout": []}
        exe = os.path.join(bd, "prog")
        for p in P if rec["built"] else []:
            a, b = run(exe, p["a"]), run(exe, p["b"])
            if "timeout" in (a["st"], b["st"]):
                rec["timedout"].append(p["id"])
                if MAX_TO and len(rec["timedout"]) >= MAX_TO:  # hanging version: stop, as for mutants
                    rec["aborted_after_timeouts"] = True
                    break
            elif "signal" in (a["st"], b["st"]):
                rec["crashed"].append(p["id"])
            elif not sir_rel.check(p["rel"], p["info"], a["out"], b["out"]):
                rec["killed"].append(p["id"])
        jd(rec, f)
        log("fault", name, "built", rec["built"], "killed", len(rec["killed"]), "crashed", len(rec["crashed"]),
            "timedout", len(rec["timedout"]), "of", len(P))
        if name == "orig":
            assert not (rec["killed"] or rec["crashed"] or rec["timedout"]), "control build disagrees with the clean baseline"
    log("faults done")


{"build": build, "cov": cov, "list": list_mutants, "clean": clean, "kill": kill, "faults": faults}[PHASE]()
