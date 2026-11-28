"""Re-run every kill cell (mutant x reached valid pair) and every seeded-fault cell (version x valid pair) of a finished
SIR pipeline directory R more times, exactly as the pipeline runs them, and record which cells change verdict.

Modes: "sir"  = sir_pipeline.py (stdout to a 16 MB-capped file, cwd /inputs, T_SIDE from env, MR checked by sir_rel)
       "tcas" = sir_tcas_pipeline.py (stdout captured, T_SIDE 5 s, relation O_a == O_b)
Cells whose pipeline verdict was a timeout are not re-run (each would cost up to 2 x T_SIDE); they are counted.
Work units (one mutant or one fault version) are split over N shards; each shard appends one JSON line per unit to OUT,
so a restarted shard skips the units it already wrote.  Verdict letters: K killed, S survived, C crash, T timeout;
a cell string is the pipeline verdict followed by the R re-run verdicts.
usage: kill_repeat.py MODE DIR R SHARD N OUT   (inside the pipeline image; DIR as the pipeline saw it)"""
import json, os, resource, subprocess, sys, tempfile, time

MODE, DIR, R, SHARD, N, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
sys.path.insert(0, "/w/scripts")
if MODE == "sir":
    import sir_rel
T_SIDE = 5.0 if MODE == "tcas" else float(os.environ.get("T_SIDE", "5"))
OUT_CAP = 16 << 20
INP = "/inputs"
B = os.path.join(DIR, "build")
pairs = {p["id"]: p for p in json.load(open(os.path.join(DIR, "pairs.json")))}
clean = json.load(open(os.path.join(DIR, "clean.json")))
valid = [pid for pid in pairs if clean[pid]["status"] == "pass"]


def run_sir(exe, side, env):
    s = side["stdin"]
    sp = None if s is None else (os.path.join(INP, s.split(":", 1)[1]) if s.startswith("inputs:") else os.path.join(DIR, "fu", s.split(":", 1)[1]))
    args = side["args"]
    if any(a.startswith("@F/") for a in args):  # grep
        args = [a.replace("@F/", os.path.join(DIR, "files") + "/") for a in args]
        env = dict(env, LC_ALL="C")
    try:
        with (open(sp, "rb") if sp else open(os.devnull, "rb")) as f, tempfile.TemporaryFile() as o:
            r = subprocess.run([exe, *args], stdin=f, stdout=o, stderr=subprocess.DEVNULL, timeout=T_SIDE, env=env, cwd=INP,
                               preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (OUT_CAP, OUT_CAP)))
            o.seek(0)
            out = o.read() if r.returncode >= 0 else b""
        return ("signal" if r.returncode < 0 else "ok", out.decode("latin-1"))
    except subprocess.TimeoutExpired:
        return ("timeout", None)


def run_tcas(exe, args, env):
    try:
        r = subprocess.run([exe, *map(str, args)], capture_output=True, timeout=T_SIDE, env=env, stdin=subprocess.DEVNULL)
        return ("signal" if r.returncode < 0 else "ok", r.stdout.decode(errors="replace").strip())
    except subprocess.TimeoutExpired:
        return ("timeout", None)


def verdict(exe, p, env):
    if MODE == "tcas":
        a, b = run_tcas(exe, p["a"], env), run_tcas(exe, p["b"], env)
    else:
        a, b = run_sir(exe, p["a"], env), run_sir(exe, p["b"], env)
    if "timeout" in (a[0], b[0]):
        return "T"
    if "signal" in (a[0], b[0]):
        return "C"
    held = (a[1] == b[1]) if MODE == "tcas" else sir_rel.check(p["rel"], p["info"], a[1], b[1])
    return "S" if held else "K"


def letter(pid, rec):
    return "K" if pid in rec["killed"] else "C" if pid in rec["crashed"] else "T" if pid in rec["timedout"] else "S"


mutants = {m["k"]: m for m in json.load(open(os.path.join(DIR, "mutants_all.json")))}
units = [("m", k) for k in sorted(mutants) if os.path.exists(os.path.join(DIR, "mutants", f"{k}.json"))]
units += [("f", f[:-5]) for f in sorted(os.listdir(os.path.join(DIR, "faults")))] if os.path.isdir(os.path.join(DIR, "faults")) else []
mine = units[SHARD::N]
done = set()
if os.path.exists(OUT):
    done = {(d["u"], d["id"]) for d in map(json.loads, open(OUT))}
fo = open(OUT, "a")
t0 = time.time()
for n, (u, uid) in enumerate(mine):
    if (u, str(uid)) in done:
        continue
    if u == "m":
        rec = json.load(open(os.path.join(DIR, "mutants", f"{uid}.json")))
        cells = rec["reached"]
        exe = os.path.join(B, "mull", "tcas_mull" if MODE == "tcas" else "prog_mull")
        env = dict(os.environ, **{mutants[uid]["id"]: "1"})
    else:
        rec = json.load(open(os.path.join(DIR, "faults", f"{uid}.json")))
        cells = valid if rec.get("built") else []
        exe = os.path.join(B, "faults", uid, "prog")
        env = dict(os.environ)
    res = {"u": u, "id": str(uid), "cells": len(cells), "timeout_not_rerun": 0, "aborted": bool(rec.get("aborted_after_timeouts")),
           "unstable": {}}
    for pid in cells:
        first = letter(pid, rec)
        if first == "T":
            res["timeout_not_rerun"] += 1
            continue
        s = first + "".join(verdict(exe, pairs[pid], env) for _ in range(R))
        if len(set(s)) > 1:
            res["unstable"][pid] = s
    fo.write(json.dumps(res) + "\n")
    fo.flush()
    print(time.strftime("%H:%M:%S"), f"shard {SHARD}/{N} {n + 1}/{len(mine)} {u}{uid} cells {len(cells)} unstable {len(res['unstable'])} "
          f"elapsed {time.time() - t0:.0f}s", flush=True)
print("SHARD DONE", flush=True)
