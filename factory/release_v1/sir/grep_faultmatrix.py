#!/usr/bin/env python3
"""SIR grep: rebuild the fault matrix of one version (clean build vs each seeded fault, -DFAULTY_<name>) on the
809-test universe and compare with info/<v>/fault-matrix.<universe>. Tests are SIR TSL lines "-P[<grep args>]"
(']' escaped as '\\]'), run from <grep>/scripts so that ../inputs/... resolves. Output compared = stdout.
Usage: grep_faultmatrix.py GREP_DIR VERSION WORK"""
import json, os, re, shlex, subprocess, sys
from pathlib import Path

G, V, W = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]).resolve()
W.mkdir(parents=True, exist_ok=True)
UNI = "v0_1.tsl.universe.v0_2.tsl.universe.v0.cov.universe"
src = G / "versions.alt/versions.seeded" / V
faults = re.findall(r"#define\s+(FAULTY_\w+)", (src / "FaultSeeds.h").read_text())


def parse(line):
    m = re.fullmatch(r"-P\s*\[(.*)\]", line.strip())
    if not m:
        return None
    try:
        return shlex.split(m.group(1).replace("\\]", "]"))
    except ValueError:
        return None


tests = [l.rstrip("\n") for l in open(G / "testplans.alt" / V / UNI, encoding="latin-1") if l.strip()]
args = [parse(t) for t in tests]


def build(name, define=None):
    exe = W / name
    if not exe.exists():
        cmd = ["gcc", "-w", "-O0", "-DHAVE_CONFIG_H", "-I", str(src), str(src / "grep.c"), "-o", str(exe)]
        if define:
            cmd.insert(1, f"-D{define}")
        subprocess.run(cmd, check=True, capture_output=True)
    return exe


def run(exe, a):
    if a is None:
        return b"UNPARSABLE"
    try:
        r = subprocess.run([str(exe), *a], capture_output=True, timeout=10, cwd=G / "scripts")
        return r.stdout
    except subprocess.TimeoutExpired:
        return b"TIMEOUT"


base = [run(build("clean"), a) for a in args]
ours = {}
for f in faults:
    exe = build(f, f)
    ours[f] = [int(run(exe, a) != b) for a, b in zip(args, base)]

# SIR fault matrix: header "<n> listversions", "<m> listtests", m test lines, then "unitest<i>:" + "<fault>:" + 0/1
lines = open(G / "info" / V / f"fault-matrix.{UNI}", encoding="latin-1").read().split("\n")
nt = int(lines[1].split()[0])
sir, cur, i = {}, -1, 2 + nt
names = []
while i < len(lines):
    s = lines[i].strip()
    if s.startswith("unitest"):
        cur = int(s[7:-1])
    elif s.endswith(":") and cur >= 0:
        names.append(s[:-1])
        sir.setdefault(s[:-1], [None] * nt)[cur] = int(lines[i + 1].strip())
        i += 1
    i += 1
rep = {"version": V, "tests": len(tests), "unparsable": sum(a is None for a in args), "faults_header": faults,
       "faults_in_matrix": sorted(sir), "per_fault": {}}
for f in faults:
    key = f"v{faults.index(f) + 1}" if f"v{faults.index(f) + 1}" in sir else None  # SIR numbers faults v1..vn in FaultSeeds.h order
    if key is None:
        rep["per_fault"][f] = {"failing_ours": sum(ours[f]), "sir": "absent"}
        continue
    s = sir[key]
    agree = sum(1 for a, b in zip(ours[f], s) if b is not None and a == b)
    rep["per_fault"][f] = {"sir_key": key, "failing_ours": sum(ours[f]), "failing_sir": sum(x for x in s if x),
                           "agree": f"{agree}/{nt}"}
json.dump(rep, open(W / f"faultmatrix_{V}.json", "w"), indent=1)
print(json.dumps(rep, indent=0)[:3000])
