#!/usr/bin/env python3
"""Rebuild a SIR program's fault matrix (orig vs each faulty version on the test universe) and compare it with the
matrix shipped in info/fault-matrix. Usage: faultmatrix.py <sir_prog_dir> <main.c> <work_dir>
Runs the SIR test lines exactly as scripts/runall.sh does (`<exe> <args>` from the program's scripts dir)."""
import json, os, re, shlex, subprocess, sys
from pathlib import Path

prog, main_c, work = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]).resolve()
work.mkdir(parents=True, exist_ok=True)
tests = [l.rstrip("\n") for l in open(prog / "testplans.alt/universe", encoding="latin-1") if l.strip()]
vers = sorted([d for d in os.listdir(prog / "versions.alt/versions.orig") if re.fullmatch(r"v\d+", d)], key=lambda v: int(v[1:]))
CFLAGS = ["-std=gnu89", "-w", "-O0", "-lm"] + os.environ.get("EXTRA_CFLAGS", "").split()

def build(src_dir, out):
    srcs = [str(p) for p in Path(src_dir).glob("*.c")]
    r = subprocess.run(["gcc", *srcs, "-I", str(src_dir), "-o", str(out), *CFLAGS], capture_output=True, text=True)
    return r.returncode == 0, r.stderr[-400:]

def run(exe, t):
    # SIR test lines are shell fragments run from <prog>/inputs (inputs referenced as ../inputs/...)
    cmd = f"{exe} {t}"
    try:
        r = subprocess.run(["bash", "-c", cmd], cwd=prog / "inputs", capture_output=True, timeout=10)
        return r.stdout + b"|rc=%d" % r.returncode
    except subprocess.TimeoutExpired:
        return b"TIMEOUT"

ok, err = build(prog / "source.alt/source.orig", work / "orig.exe")
assert ok, err
base = [run(work / "orig.exe", t) for t in tests]
ours = {}
for v in vers:
    ok, err = build(prog / "versions.alt/versions.orig" / v, work / f"{v}.exe")
    if not ok:
        ours[v] = None; print(v, "BUILD FAIL", err); continue
    ours[v] = [int(run(work / f"{v}.exe", t) != b) for t, b in zip(tests, base)]

# parse SIR fault matrix
lines = open(prog / "info/fault-matrix", encoding="latin-1").read().split("\n")
nv, nt = int(lines[0].split()[0]), int(lines[1].split()[0])
sir = {v: [None] * nt for v in vers}
i, cur_t = 2 + nt, -1
while i < len(lines):
    s = lines[i].strip()
    if s.startswith("unitest"):
        cur_t = int(s[7:-1])
    elif re.fullmatch(r"v\d+:", s):
        sir[s[:-1]][cur_t] = int(lines[i + 1].strip()); i += 1
    i += 1
rep = {"program": prog.name, "tests": len(tests), "versions": len(vers), "per_version": {}}
agree_all = 0
for v in vers:
    o, s = ours[v], sir[v]
    if o is None:
        rep["per_version"][v] = "build_fail"; continue
    same = sum(1 for a, b in zip(o, s) if a == b)
    rep["per_version"][v] = {"failing_ours": sum(o), "failing_sir": sum(x for x in s if x is not None), "agree": f"{same}/{nt}"}
    agree_all += same == nt
rep["versions_fully_agreeing"] = f"{agree_all}/{len(vers)}"
json.dump(rep, open(work / "faultmatrix_report.json", "w"), indent=1)
json.dump({"tests": tests, "matrix": ours}, open(work / "faultmatrix_ours.json", "w"))
print(json.dumps({k: rep[k] for k in ("program", "tests", "versions", "versions_fully_agreeing")}))
for v, x in rep["per_version"].items():
    if x == "build_fail" or x["agree"] != f"{nt}/{nt}": print(" ", v, x)
