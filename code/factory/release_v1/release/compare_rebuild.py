"""Compare a rebuild of one small-tier subject (raw output of sir_pipeline.py / sir_tcas_pipeline.py) with its
published package, cell by cell: pairs, validity, per-side coverage, the mutant population and every kill, crash and
timeout. Used by sir/rebuild_check.sh; independent of the packer (it reads the package with plain json/numpy).

usage: python3 compare_rebuild.py RAW_DIR PACKAGE_DIR [--smoke]       exit 0 iff everything matches

--smoke: the rebuild measured coverage for a subset of the pairs only (SMOKE_PAIRS). Pairs, validity, the coverage
universe and the mutant population are still compared in full; coverage per side and the kill, crash and timeout cells
are compared on that subset; seeded faults are compared only if the rebuild ran them.
"""
import json
import sys
from pathlib import Path

import numpy as np

raw, pkg = Path(sys.argv[1]), Path(sys.argv[2])
smoke = "--smoke" in sys.argv[3:]


def jl(p):
    return json.loads(Path(p).read_text())


def argv(x):
    if isinstance(x, dict):
        x = x.get("argv", x.get("args"))
    return [str(v) for v in x]


report, failed = [], False


def check(name, ok, detail=""):
    global failed
    failed |= not ok
    report.append(f"{'OK  ' if ok else 'DIFF'} {name}" + (f": {detail}" if detail else ""))


# pairs: same generator names, same inputs
P, R = jl(pkg / "pairs.json"), jl(raw / "pairs.json")
pid = {p["name"]: p["id"] for p in P}
rawp = {p.get("name", p.get("id")): p for p in R}
diff = [n for n in pid if n not in rawp or (argv(rawp[n]["a"]), argv(rawp[n]["b"])) !=
        (argv(P[pid[n]]["a"]), argv(P[pid[n]]["b"]))]
check("pairs", not diff and len(rawp) == len(P), f"{len(P)} published, {len(rawp)} rebuilt, {len(diff)} differ {diff[:3]}")

# validity: pass / not pass per pair
C, RC = jl(pkg / "clean.json"), jl(raw / "clean.json")
pub_valid = {n for n, i in pid.items() if C[str(i)]["status"] == "pass"}
raw_valid = {n for n, v in RC.items() if v["status"] == "pass"}
check("valid pairs", pub_valid == raw_valid, f"{len(pub_valid)} published, {len(raw_valid)} rebuilt, "
      f"{len(pub_valid ^ raw_valid)} differ {sorted(pub_valid ^ raw_valid)[:3]}")

# coverage of every valid pair and side: covered lines (as file:line), raw line counts, branches, functions
em = jl(pkg / "elements_meta.json")
meta = jl(raw / "cov_meta.json")
meta = meta[0] if isinstance(meta, list) else meta
raw_lines = [f"{meta['name']}:{ln}" for ln in meta["lines"]]
check("coverage universe", raw_lines == em["lines"], f"{len(em['lines'])} published lines, {len(raw_lines)} rebuilt")
z = np.load(pkg / "elements.npz")
cov = {json.loads(line)["id"]: json.loads(line) for line in open(raw / "cov.jsonl")}
scope = pub_valid & set(cov) if smoke else pub_valid  # full check: every valid pair must have coverage (KeyError otherwise)
if smoke:
    check("smoke subset", len(scope) > 0, f"{len(scope)} of {len(pub_valid)} valid pairs measured")
bad = {"line": 0, "count": 0, "branch": 0, "func": 0}
for n in sorted(scope):
    i = pid[n]
    for s in "ab":
        r = cov[n][s]
        lc = np.asarray(r["l"])
        if set(z[f"{i}_{s}_line"].tolist()) != set(np.flatnonzero(lc > 0).tolist()):
            bad["line"] += 1
        elif f"{i}_{s}_line_count" in z.files and not np.array_equal(z[f"{i}_{s}_line_count"], lc[z[f"{i}_{s}_line"]]):
            bad["count"] += 1
        if set(z[f"{i}_{s}_branch"].tolist()) != set(np.flatnonzero(np.asarray(r["b"]) > 0).tolist()):
            bad["branch"] += 1
        if set(z[f"{i}_{s}_func"].tolist()) != set(np.flatnonzero(np.asarray(r["f"]) > 0).tolist()):
            bad["func"] += 1
check("coverage per side", not any(bad.values()), f"{2 * len(scope)} sides; sides differing: {bad}")

# mutants: same population (Mull ids), same kills / crashes / timeouts on valid pairs
M = {m["id"]: m for m in jl(pkg / "mutants_all.json")}
RM = jl(raw / "mutants_all.json")
check("mutant population", set(M) == {m["id"] for m in RM}, f"{len(M)} published, {len(RM)} rebuilt")
names = {i: n for n, i in pid.items()}
cells, differ = 0, []
for m in RM:
    rec = jl(raw / "mutants" / f"{m['k']}.json")
    pub = M.get(m["id"])
    if pub is None:
        continue
    for key_pub, key_raw in (("kills", "killed"), ("crashes", "crashed"), ("timedout", "timedout")):
        a = {names[i] for i in pub[key_pub]} & scope
        b = set(rec[key_raw]) & scope
        cells += len(a | b)
        if a != b:
            differ.append((m["id"].split(":")[0] + ":" + str(m["line"]), key_pub, len(a - b), len(b - a)))
killed_pub = sum(1 for m in M.values() if m["kills"])
# Known undefined behaviour (factory README, "Rebuild check"): this mutant removes exit(0) at the end of main, so the
# mutated function runs into the next function in the binary, a copy of main that reads argc/argv from leftover
# registers. Whether that prints the usage and exits 1 or dereferences a junk argv (SIGSEGV) depends on the machine
# (glibc picks CPU-specific code paths). Only its "crashes" list may differ; everything else must match.
KNOWN_UB = {"cxx_remove_void_call:/w/out/tcas_xie/build/mull/tcas.c:172:5:172:12"}
ub_ids = {m["id"].split(":")[0] + ":" + str(m["line"]): m["id"] for m in RM}
arch_only = [d for d in differ if d[1] == "crashes" and ub_ids.get(d[0]) in KNOWN_UB]
differ = [d for d in differ if d not in arch_only]
check("kill matrix", not differ, f"{len(RM)} mutants, {killed_pub} killed (published), {cells} non-empty cells, "
      f"{len(differ)} mutant outcome lists differ {differ[:3]}")
if arch_only:
    report.append(f"NOTE known machine-dependent outcome (undefined behaviour after a removed exit call), not counted: "
                  f"{arch_only}")

# seeded faults (optional: faults/ in both): every version's kills, crashes and timeouts
if smoke and not (raw / "faults").is_dir():
    report.append("NOTE seeded faults not rebuilt in the smoke test")
elif (raw / "faults").is_dir() or (pkg / "faults").is_dir():
    pub_f = {f.name for f in (pkg / "faults").glob("*.json")}
    raw_f = {f.name for f in (raw / "faults").glob("*.json")}
    fdiff = [(n[:-5], "only in package") for n in sorted(pub_f - raw_f)] + \
            [(n[:-5], "only in rebuild") for n in sorted(raw_f - pub_f)]
    nver = 0
    for name in sorted(pub_f & raw_f):
        f, rf = pkg / "faults" / name, raw / "faults" / name
        pub = jl(f)
        nver += 1
        rec = jl(rf)
        if bool(pub.get("built", True)) != bool(rec.get("built", True)):
            fdiff.append((name[:-5], "built"))
        for key_pub, key_raw in (("kills", "killed"), ("crashes", "crashed"), ("timedout", "timedout")):
            if {names[i] for i in pub.get(key_pub, [])} != set(rec.get(key_raw, [])) & pub_valid:
                fdiff.append((name[:-5], key_pub))
    check("seeded faults", not fdiff, f"{nver} versions compared, {len(fdiff)} differ {fdiff[:3]}")

print("\n".join(report))
what = f"SMOKE TEST ({len(scope)} pairs)" if smoke else "REBUILD"
print(f"{what} MATCHES THE PUBLISHED PACKAGE" if not failed else f"{what} DIFFERS FROM THE PUBLISHED PACKAGE")
sys.exit(1 if failed else 0)
