#!/usr/bin/env python3
"""Independent audit of finished MTEval subjects (24/11/2026).
Reads only; recomputes everything from pairs.json, clean.json, elements.npz, elements_meta.json, mutants/*.json.
usage: audit_bench.py NAME ANALYSIS_DIR [KIT_DIR] [SIR_INPUTS_DIR]  -> prints a JSON report
"""
import glob, json, os, random, statistics, sys
from collections import Counter, defaultdict
import numpy as np
from scipy import stats

NAME, D = sys.argv[1], sys.argv[2]
KIT = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
SIRIN = sys.argv[4] if len(sys.argv) > 4 else None
R = {"subject": NAME, "dir": D}

TABLE4 = {  # Ba et al. ISSTA 2026, Table 4: (line %, MS %, MC %)
    "sqlite": {"where": (21.84, 1.91, 1.96), "groupby": (22.49, 1.83, 1.87), "having": (22.61, 1.70, 1.42),
               "distinct": (22.14, 1.70, 2.14), "aggregate": (22.79, 2.47, 2.56), "norec": (22.68, 1.59, 2.94)},
    "duckdb": {"where": (20.45, 2.33, 3.37), "groupby": (21.47, 2.55, 3.82), "having": (21.17, 2.39, 3.45),
               "distinct": (21.29, 2.13, 3.52), "aggregate": (20.99, 2.64, 4.31), "norec": (20.35, 1.68, 5.97)},
}

pairs = json.load(open(f"{D}/pairs.json"))
clean = json.load(open(f"{D}/clean.json"))
meta = json.load(open(f"{D}/elements_meta.json"))
kinds = meta.get("kinds", ["line", "branch", "func"])
if isinstance(kinds, int):
    kinds = ["line", "branch", "func"][:kinds]
n = {k: meta[f"n_{k}"] for k in kinds}
ids = [p["id"] for p in pairs]

# ---------------------------------------------------------------- 1. pairs / baseline
s = {}
s["n_pairs"] = len(pairs)
s["ids_contiguous"] = ids == list(range(len(pairs)))
s["fields"] = sorted(pairs[0].keys())
s["missing_mr_or_suite"] = sum(1 for p in pairs if "mr" not in p or "suite" not in p)
s["per_mr"] = dict(Counter(p["mr"] for p in pairs))
s["clean_keys_match"] = sorted(map(int, clean)) == ids
s["clean_status"] = dict(Counter(v["status"] for v in clean.values()))
s["clean_has_time"] = all("t" in v for v in clean.values())
valid = sorted(int(k) for k, v in clean.items() if v["status"] == "pass")
vset = set(valid)
mr = {p["id"]: p["mr"] for p in pairs}
suite = {p["id"]: p.get("suite", 0) for p in pairs}
spm = defaultdict(Counter)
for p in valid:
    spm[mr[p]][suite[p]] += 1
s["suite_sizes_valid"] = {m: {str(k): v for k, v in sorted(c.items())} for m, c in spm.items()}
R["pairs"] = s

# ---------------------------------------------------------------- 2. coverage integrity
z = np.load(f"{D}/elements.npz")
files = set(z.files)
c = Counter()
A, B, X = {}, {}, {}
xsz, usz = [], []
for pid in valid:
    for side in "ab":
        for k in kinds + ["hits"]:
            key = f"{pid}_{side}_{k}"
            if key not in files:
                c[f"missing_{k}"] += 1
                continue
            arr = z[key]
            if k == "hits":
                ln = z[f"{pid}_{side}_line"]
                if len(arr) != len(ln):
                    c["hits_len_mismatch"] += 1
                if len(arr) and arr.min() < 0:  # hits = floor(log2(count)): 0 = hit once
                    c["hits_lt0"] += 1
                continue
            if arr.dtype.kind not in "iu":
                c[f"dtype_{k}"] += 1
            if len(arr) == 0:
                c[f"empty_{k}"] += 1
                continue
            if arr.min() < 0 or arr.max() >= n[k]:
                c[f"out_of_range_{k}"] += 1
            if len(arr) > 1 and not np.all(np.diff(arr) > 0):
                c[f"not_sorted_unique_{k}"] += 1
    a, b = z[f"{pid}_a_line"], z[f"{pid}_b_line"]
    A[pid], B[pid] = a, b
    X[pid] = np.setxor1d(a, b, assume_unique=True)
    xsz.append(len(X[pid]))
    usz.append(len(np.union1d(a, b)))
cov = {"violations": dict(c), "n_line": n.get("line"), "n_branch": n.get("branch"), "n_func": n.get("func"),
       "has_hits": any(f.endswith("_hits") for f in list(files)[:50]) or "0_a_hits" in files,
       "pairs_with_identical_line_cov": sum(1 for v in xsz if v == 0),
       "frac_identical": round(sum(1 for v in xsz if v == 0) / len(xsz), 4),
       "median_xor_lines": float(np.median(xsz)), "median_union_lines": float(np.median(usz))}
R["coverage"] = cov

# ---------------------------------------------------------------- 3. mutants / kill matrix
muts = [json.load(open(f)) for f in sorted(glob.glob(f"{D}/mutants/*.json"))]
li = {l: i for i, l in enumerate(meta["lines"])}
cover_of = defaultdict(set)  # line index -> valid pairs covering it on either side
for pid in valid:
    for i in np.union1d(A[pid], B[pid]):
        cover_of[int(i)].add(pid)
m = {"n_files": len(muts), "status": dict(Counter(x["status"] for x in muts)),
     "dup_ids": len(muts) - len({x["id"] for x in muts})}
kc = Counter()
killsets, ksz, killed_by_mr = [], [], Counter()
for x in muts:
    ks = set(x.get("kills", []))
    cr = set(x.get("crashes", []))
    e = x.get("elem")
    if e not in li:
        kc["elem_not_in_coverage_lines"] += 1
        reach = None
    else:
        reach = cover_of.get(li[e], set())
        if isinstance(x.get("reached"), int) and x["reached"] != len(reach):
            kc["reached_count_mismatch"] += 1
    if not ks:
        continue
    kc["killed"] += 1
    if ks - vset:
        kc["kills_on_invalid_pairs"] += 1
    if ks & cr:
        kc["kill_and_crash_same_pair"] += 1
    if reach is not None:
        nr = len(ks - reach)
        if nr:
            kc["killed_by_pair_not_reaching_line"] += 1
            kc["kill_cells_not_reaching"] += nr
        if ks == reach:
            kc["killset_equals_reachset"] += 1
    kc["kill_cells"] += len(ks)
    killsets.append(frozenset(ks))
    ksz.append(len(ks))
    for mm in {mr[p] for p in ks}:
        killed_by_mr[mm] += 1
    if len(ks) > 0.5 * len(valid):
        kc["broad_kill_gt50pct_pairs"] += 1
m.update(dict(kc))
m["crash_only_mutants"] = sum(1 for x in muts if not x.get("kills") and x.get("crashes"))
m["timeout_mutants"] = sum(1 for x in muts if x.get("timedout"))
m["distinct_killsets"] = len(set(killsets))
m["killset_size_min_med_max"] = [min(ksz), float(np.median(ksz)), max(ksz)] if ksz else None
m["killed_mutants_per_mr"] = dict(killed_by_mr)
pop = f"{D}/mull_population.json"
m["population"] = json.load(open(pop)) if os.path.exists(pop) else None
R["mutants"] = m

# ---------------------------------------------------------------- 4. inputs re-executable?
inp = Counter()
if KIT:
    kp = json.load(open(f"{KIT}/pairs.json"))
    for p in kp:
        for side in ("a", "b"):
            f = p.get(side)
            if isinstance(f, str):
                inp["checked"] += 1
                if not os.path.isfile(os.path.join(KIT, f)) or os.path.getsize(os.path.join(KIT, f)) == 0:
                    inp["missing_or_empty"] += 1
else:
    for p in pairs:
        for side in ("a", "b"):
            v = p.get(side)
            if isinstance(v, list):
                inp["inline_args"] += 1
                continue
            if isinstance(v, dict):
                st = v.get("stdin")
                if not st:
                    inp["args_only"] += 1
                    continue
                kind, path = st.split(":", 1)
                base = os.path.join(D, "fu") if kind == "fu" else SIRIN
                inp[f"ref_{kind}"] += 1
                if not base or not os.path.isfile(os.path.join(base, path)):
                    inp[f"missing_{kind}" + ("_not_in_release" if kind == "inputs" else "")] += 1
R["inputs"] = dict(inp)

# ---------------------------------------------------------------- 5. manifest
if KIT and os.path.exists(f"{KIT}/MANIFEST.sha256"):
    R["manifest"] = "see sha256sum -c (run separately)"
else:
    R["manifest"] = "absent in " + D

# ---------------------------------------------------------------- 6. paper comparison
def suite_cov(S, arrs):
    return len(np.unique(np.concatenate([arrs[p] for p in S]))) if S else 0

rep = []
if NAME in TABLE4:
    pop_n = m["population"]["exported"] if m["population"] else len(muts)
    K = defaultdict(set)
    for i, x in enumerate(muts):
        for p in x.get("kills", []):
            K[p].add(i)
    for mm, (pl, pms, pmc) in TABLE4[NAME].items():
        cl, cm, kk = [], [], []
        for s_ in range(1, 11):
            S = [p for p in valid if mr[p] == mm and suite[p] == s_]
            U = {p: np.union1d(A[p], B[p]) for p in S}
            cl.append(100 * suite_cov(S, U) / n["line"])
            cm.append(100 * suite_cov(S, X) / n["line"])
            kk.append(len(set().union(*(K[p] for p in S))) if S else 0)
        ol, om = statistics.mean(cl), statistics.mean(cm)
        oms = 100 * statistics.mean(kk) / pop_n
        rep.append({"mr": mm, "line": round(ol, 2), "paper_line": pl, "R2_line_pm15pct": abs(ol - pl) <= .15 * pl,
                    "mc": round(om, 2), "paper_mc": pmc, "R3_mc_pm50pct": abs(om - pmc) <= .5 * pmc and om < ol,
                    "ms_harness_only_sample": round(oms, 2), "paper_ms": pms,
                    "R4_x2_harness_only": pms / 2 <= oms <= 2 * pms,
                    "cv_line": round(statistics.pstdev(cl) / ol, 3), "cv_mc": round(statistics.pstdev(cm) / om, 3) if om else None})
    R["table4"] = rep
else:
    # Asrafi et al. (SSIRI 2011)-style: units = (MR test set, mutant); coverage on the original program;
    # detected = the set kills the mutant; histogram of coverage -> FDP = (#detecting units in bin)/(#units);
    # Pearson(bin centre, FDP). Also with units = single pairs (finer).
    killable = [x for x in muts if x["status"] == "ok"]
    Ks = [set(x.get("kills", [])) for x in killable]
    def asrafi(units, covs, nb=6):
        h, edges = np.histogram(covs, bins=nb)
        cen = (edges[:-1] + edges[1:]) / 2
        tot = len(covs)
        det = np.zeros(nb)
        cnt = np.zeros(nb)
        idx = np.clip(np.digitize(covs, edges[1:-1]), 0, nb - 1)
        for (S, d), b in zip(units, idx):
            cnt[b] += 1
            det[b] += d
        ok = cnt > 0
        fdp = det[ok] / tot
        fdpr = det[ok] / cnt[ok]
        r1 = stats.pearsonr(cen[ok], fdp)[0] if ok.sum() > 2 else None
        r2 = stats.pearsonr(cen[ok], fdpr)[0] if ok.sum() > 2 else None
        return {"bins": [round(float(x), 2) for x in cen[ok]], "n_per_bin": cnt[ok].astype(int).tolist(),
                "FDPR": [round(float(x), 3) for x in fdpr], "pearson_FDP": None if r1 is None else round(float(r1), 3),
                "pearson_FDPR": None if r2 is None else round(float(r2), 3)}
    out = {}
    for kind in ("line", "branch"):
        arr = {pid: np.union1d(z[f"{pid}_a_{kind}"], z[f"{pid}_b_{kind}"]) for pid in valid}
        # (a) suite level: 10 suites per MR
        units, covs = [], []
        for mm in sorted({mr[p] for p in valid}):
            for s_ in range(1, 11):
                S = [p for p in valid if mr[p] == mm and suite[p] == s_]
                if not S:
                    continue
                cv = 100 * suite_cov(S, arr) / n[kind]
                Sset = set(S)
                for ks in Ks:
                    units.append((None, bool(ks & Sset)))
                    covs.append(cv)
        out[f"{kind}_suite_level"] = asrafi(units, np.array(covs)) | {"cov_range": [round(min(covs), 2), round(max(covs), 2)]}
        # (b) MR level as in Asrafi (whole MR test set): one coverage value per MR
        units, covs = [], []
        for mm in sorted({mr[p] for p in valid}):
            S = [p for p in valid if mr[p] == mm]
            cv = 100 * suite_cov(S, arr) / n[kind]
            Sset = set(S)
            for ks in Ks:
                units.append((None, bool(ks & Sset)))
                covs.append(cv)
        out[f"{kind}_mr_level_cov"] = sorted({round(v, 2) for v in covs})
        # (c) pair level
        units, covs = [], []
        rnd = random.Random(1)
        sample = valid if len(valid) <= 1500 else rnd.sample(valid, 1500)
        for pid in sample:
            cv = 100 * len(arr[pid]) / n[kind]
            for ks in Ks:
                units.append((None, pid in ks))
                covs.append(cv)
        out[f"{kind}_pair_level"] = asrafi(units, np.array(covs))
    # MC (line XOR) at suite level, same design, for comparison with plain coverage
    units, covs = [], []
    for mm in sorted({mr[p] for p in valid}):
        for s_ in range(1, 11):
            S = [p for p in valid if mr[p] == mm and suite[p] == s_]
            if not S:
                continue
            cv = 100 * suite_cov(S, X) / n["line"]
            Sset = set(S)
            for ks in Ks:
                units.append((None, bool(ks & Sset)))
                covs.append(cv)
    out["mc_line_suite_level"] = asrafi(units, np.array(covs)) | {"cov_range": [round(min(covs), 2), round(max(covs), 2)]}
    out["paper_tcas"] = {"line_vs_FDP": 0.69, "branch_vs_FDP": 0.56}
    R["asrafi_style"] = out

print(json.dumps(R, indent=1, default=str))
