#!/usr/bin/env python3
"""Real-fault ground truth for grep: the 15 GNU grep regression errors of CoREBench (Boehme & Roychoudhury, ISSTA 2014,
github.com/mboehme/corebench). For each error, CoREBench builds the version before the fixing commit (buggy) and the
fixing commit (fixed); BIN_DIR/<fix>/{buggy,fixed} are those binaries, copied out of the CoREBench image.

Every valid pair (clean.json status pass) of each pair directory runs on both versions, as in the kill phase of
sir_pipeline.py (cwd /inputs, C locale, @F/ files from the pair directory, T_SIDE seconds per side, stdout capped).
Per error and pair:
  detect     the MR's output relation (sir_rel.check) is violated on buggy and holds on fixed
             (the definition used for the SQLite real bugs in mc-validity common/code/realbugs.py)
  na         a side crashed or timed out on either version
  viol_both  the relation is violated on both versions (the pair does not fit these grep versions)
  out_diff   some side's output differs between buggy and fixed: the error shows in the output, whether or not
             the MR catches it (an upper bound for what an output oracle on these inputs could detect)
The CoREBench grep versions (2.6-2.13) are newer than the SIR grep the pairs were made for (2.4.2).

LOCALE (default C, the locale the pairs were made and run in) can be set to e.g. en_US.UTF-8: many CoREBench grep
errors show only in a multibyte locale.

Usage: grep_realbugs.py BIN_DIR OUT.json PAIR_DIR [PAIR_DIR ...]      env: T_SIDE, WORKERS, LOCALE"""
import json
import os
import resource
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sir_rel

INP = "/inputs"
T_SIDE = float(os.environ.get("T_SIDE", "2"))
OUT_CAP = 16 << 20
LOCALE = os.environ.get("LOCALE", "C")


def run(exe, side, pdir):
    args = [a.replace("@F/", os.path.join(pdir, "files") + "/") for a in side["args"]]
    st = side.get("stdin")
    sp = None if st is None else (os.path.join(INP, st.split(":", 1)[1]) if st.startswith("inputs:")
                                  else os.path.join(pdir, "fu", st.split(":", 1)[1]))
    env = dict(os.environ, LC_ALL=LOCALE)
    try:
        with (open(sp, "rb") if sp else open(os.devnull, "rb")) as f, tempfile.TemporaryFile() as o:
            r = subprocess.run([exe, *args], stdin=f, stdout=o, stderr=subprocess.DEVNULL, timeout=T_SIDE, env=env, cwd=INP,
                               preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (OUT_CAP, OUT_CAP)))
            o.seek(0)
            return None if r.returncode < 0 else o.read().decode("latin-1")
    except subprocess.TimeoutExpired:
        return None


def one_bug(job):
    fix, bdir, pdirs = job
    exe = {v: os.path.join(bdir, fix, v) for v in ("buggy", "fixed")}
    res = {}
    for pdir in pdirs:
        name = os.path.basename(pdir.rstrip("/"))
        clean = json.load(open(os.path.join(pdir, "clean.json")))
        r = {"pairs": 0, "detect": [], "na": [], "viol_both": [], "out_diff": []}
        for p in json.load(open(os.path.join(pdir, "pairs.json"))):
            if clean.get(str(p["id"]), {}).get("status") != "pass":
                continue
            r["pairs"] += 1
            o = {v: (run(exe[v], p["a"], pdir), run(exe[v], p["b"], pdir)) for v in exe}
            if None in o["buggy"] or None in o["fixed"]:
                r["na"].append(p["id"])
                continue
            if o["buggy"] != o["fixed"]:
                r["out_diff"].append(p["id"])
            vb = not sir_rel.check(p["rel"], p["info"], *o["buggy"])
            vf = not sir_rel.check(p["rel"], p["info"], *o["fixed"])
            if vb and vf:
                r["viol_both"].append(p["id"])
            elif vb:
                r["detect"].append(p["id"])
        res[name] = r
    return fix, res


def main():
    bdir, out, pdirs = sys.argv[1], sys.argv[2], sys.argv[3:]
    fixes = sorted(d for d in os.listdir(bdir) if os.path.isfile(os.path.join(bdir, d, "buggy")))
    done = json.load(open(out)) if os.path.exists(out) else {}
    pending = [(f, bdir, pdirs) for f in fixes if f not in done]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", "4"))) as ex:
        for fix, res in ex.map(one_bug, pending):
            done[fix] = res
            json.dump(done, open(out + ".tmp", "w"), indent=1)
            os.replace(out + ".tmp", out)
            print(fix, {k: {kk: (len(vv) if isinstance(vv, list) else vv) for kk, vv in v.items()} for k, v in res.items()},
                  flush=True)


if __name__ == "__main__":
    main()
