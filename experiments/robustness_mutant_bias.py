"""Robustness of the adequacy-metric ranking to mutant-set bias (MTEval v1 packages).

For every package the script
  1. recomputes expected_metrics.json from the raw files (line, branch, func, mc_line, ms per MR and suite)
     and fails if any value differs (Level A check);
  2. builds several ground truths from the same kill data:
       G0 ms_all         killed / run set                       (the protocol, as published)
       G1 ms_killable    killed / mutants killed by any pair    (equivalent-mutant correction, Inozemtseva & Holmes 2014)
       G2 ms_subsuming   MS over dynamic subsuming mutants      (redundancy correction, Ammann et al. 2014; Papadakis et al. 2016)
       G3 ms_no_dominant MS without cxx_replace_scalar_call and cxx_assign_const
       G4 ms_op_balanced mean of per-operator-family MS (each family weighted equally)
       G5 ms_no_crash    kill cells that are also crash cells removed
       G7 ms_random      control for G2: random killable mutants, same number as the subsuming set (mean tau over 30 draws)
       G6 faults         share of SIR seeded faults (or real bugs) detected
  3. computes Kendall tau-b between each metric and each ground truth over the suites of one MR, on two suite designs:
       D1 the 10 published suites of each MR
       D2 200 resampled suites per MR of the same size (more statistical power; seeded)
  4. writes per-cell results and an aggregate table.

Usage: python experiments/robustness_mutant_bias.py <package_dir> [<package_dir> ...] --out experiments/outputs/robustness
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from collections import Counter, defaultdict

import numpy as np
from scipy.stats import bootstrap, kendalltau

METRICS = ["line", "branch", "func", "mc_line"]
GTS = ["ms_all", "ms_killable", "ms_subsuming", "ms_no_dominant", "ms_op_balanced", "ms_no_crash", "faults", "ms_random"]
DOMINANT = {"cxx_replace_scalar_call", "cxx_assign_const"}
N_RESAMPLED = 200
N_RANDOM_SETS = 30


def family(op: str) -> str:
    o = op.removeprefix("cxx_")
    if "call" in o:
        return "call"
    if "const" in o or o.startswith("init"):
        return "constant"
    if any(o.startswith(r + "_to_") for r in ("eq", "ne", "lt", "le", "gt", "ge")):
        return "relational"
    if any(t in o for t in ("and", "or", "not", "negation", "xor")) and "assign" not in o:
        return "logical"
    return "arithmetic"


def seed_of(*parts) -> int:
    return int(hashlib.sha256(":".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def popcount_rows(packed: np.ndarray) -> np.ndarray:
    return np.unpackbits(packed, axis=-1).sum(axis=-1)


def subsuming(kill_bits: np.ndarray) -> list[int]:
    """Indices (into kill_bits rows) of dynamic subsuming mutants: killed, and no other mutant's kill set is a strict subset.

    Mutants with identical kill sets form one class; one representative is kept."""
    n = kill_bits.shape[0]
    sizes = popcount_rows(kill_bits)
    keep, seen = [], set()
    for i in np.argsort(sizes, kind="stable"):
        if sizes[i] == 0:
            continue
        key = kill_bits[i].tobytes()
        if key in seen:
            continue
        # j subsumes-or-equals i when kills(j) is a subset of kills(i): (kills(j) & ~kills(i)) == 0
        sub = ~np.any(kill_bits & ~kill_bits[i], axis=1) & (sizes > 0)
        sub[i] = False
        strict = sub & (sizes < sizes[i])
        if not strict.any():
            keep.append(int(i))
            seen.add(key)
    del n
    return keep


class Package:
    def __init__(self, path: str):
        self.path = path
        j = lambda n: json.load(open(os.path.join(path, n)))  # noqa: E731
        self.meta = j("subject_meta.json")
        self.name = self.meta.get("subject") or os.path.basename(path)
        self.pairs = j("pairs.json")
        clean = j("clean.json")
        self.valid = sorted(int(k) for k, v in clean.items() if v.get("status") == "pass")
        self.vidx = {p: i for i, p in enumerate(self.valid)}
        self.expected = j("expected_metrics.json")
        self.emeta = j("elements_meta.json")
        muts = j("mutants_all.json")
        self.mutants = muts if isinstance(muts, list) else muts["mutants"]
        pop = j("population.json")
        run = pop.get("run_set", {})
        self.run_set = set(run["mids"]) if isinstance(run, dict) and "mids" in run else {m["mid"] for m in self.mutants}
        self.faults = []
        fdir = os.path.join(path, "faults")
        if os.path.isdir(fdir):
            for f in sorted(os.listdir(fdir)):
                d = json.load(open(os.path.join(fdir, f)))
                if d.get("version") != "orig" and d.get("built", True):
                    self.faults.append(d)
        for n in ("realbugs.json",):
            if os.path.exists(os.path.join(path, n)):
                self.realbugs = j(n)

    # ---------- coverage ----------
    def coverage_bits(self):
        z = np.load(os.path.join(self.path, "elements.npz"))
        n = {k: self.emeta[f"n_{k}"] for k in ("line", "branch", "func")}
        n["mc_line"] = n["line"]
        nv = len(self.valid)
        bits = {k: np.zeros((nv, n[k]), dtype=bool) for k in ("line", "branch", "func", "mc_line")}
        for i, pid in enumerate(self.valid):
            for k in ("line", "branch", "func"):
                a = z.get(f"{pid}_a_{k}")
                b = z.get(f"{pid}_b_{k}")
                if a is not None:
                    bits[k][i, a] = True
                if b is not None:
                    bits[k][i, b] = True
                if k == "line":
                    xa = np.zeros(n["line"], dtype=bool)
                    xb = np.zeros(n["line"], dtype=bool)
                    if a is not None:
                        xa[a] = True
                    if b is not None:
                        xb[b] = True
                    bits["mc_line"][i] = xa ^ xb
        self.n = {**n, "mc_line": n["line"]}
        self.cov = {k: np.packbits(v, axis=1) for k, v in bits.items()}

    # ---------- kills ----------
    def kill_bits(self):
        nv = len(self.valid)
        rows, crash_rows, ops, mids = [], [], [], []
        for m in self.mutants:
            if m["mid"] not in self.run_set:
                continue
            k = np.zeros(nv, dtype=bool)
            c = np.zeros(nv, dtype=bool)
            for p in m.get("kills") or []:
                if p in self.vidx:
                    k[self.vidx[p]] = True
            for p in m.get("crashes") or []:
                if p in self.vidx:
                    c[self.vidx[p]] = True
            rows.append(k)
            crash_rows.append(c)
            ops.append(m.get("op") or "unknown")
            mids.append(m["mid"])
        self.K = np.array(rows, dtype=bool).reshape(len(rows), nv)
        self.C = np.array(crash_rows, dtype=bool).reshape(len(rows), nv)
        self.ops = ops
        self.fam = [family(o) for o in ops]
        self.mids = mids
        F = []
        for f in self.faults:
            r = np.zeros(nv, dtype=bool)
            for p in f.get("kills") or []:
                if p in self.vidx:
                    r[self.vidx[p]] = True
            F.append(r)
        self.F = np.array(F, dtype=bool).reshape(len(F), nv)
        killable = self.K.any(axis=1)
        self.killable = killable
        self.subs = subsuming(np.packbits(self.K, axis=1))
        rng = np.random.default_rng(seed_of("random-mutants", self.name))
        pool = np.flatnonzero(killable)
        self.random_sets = [rng.choice(pool, size=len(self.subs), replace=False) for _ in range(N_RANDOM_SETS)] if len(pool) else []
        self.no_dom = np.array([o not in DOMINANT for o in ops])

    # ---------- per-suite values ----------
    def suite_values(self, idx: np.ndarray) -> dict:
        """idx: positions into self.valid."""
        out = {}
        for k in METRICS:
            u = np.bitwise_or.reduce(self.cov[k][idx], axis=0)
            out[k] = float(np.unpackbits(u)[: self.n[k]].sum() / self.n[k]) if self.n[k] else math.nan
        killed = self.K[:, idx].any(axis=1)
        nrun = len(self.mids)
        out["killed"] = int(killed.sum())
        out["ms_all"] = killed.sum() / nrun if nrun else math.nan
        out["ms_killable"] = killed.sum() / self.killable.sum() if self.killable.any() else math.nan
        out["ms_subsuming"] = killed[self.subs].mean() if self.subs else math.nan
        out["ms_random"] = [float(killed[r].mean()) for r in self.random_sets]
        nd = self.no_dom & self.killable
        out["ms_no_dominant"] = killed[nd].mean() if nd.any() else math.nan
        fams = defaultdict(list)
        for i, f in enumerate(self.fam):
            if self.killable[i]:
                fams[f].append(killed[i])
        out["ms_op_balanced"] = float(np.mean([np.mean(v) for v in fams.values()])) if fams else math.nan
        kc = (self.K[:, idx] & ~self.C[:, idx]).any(axis=1)
        out["ms_no_crash"] = kc.sum() / nrun if nrun else math.nan
        out["faults"] = float(self.F[:, idx].any(axis=1).mean()) if len(self.F) else math.nan
        return out

    def suites_published(self) -> dict:
        by = defaultdict(lambda: defaultdict(list))
        for p in self.pairs:
            s = p.get("suite", 0)
            if s and p["id"] in self.vidx:
                by[p["mr"]][s].append(self.vidx[p["id"]])
        return {mr: {s: np.array(sorted(v)) for s, v in sorted(d.items())} for mr, d in by.items()}

    def suites_resampled(self, published: dict) -> dict:
        pool = defaultdict(list)
        for p in self.pairs:
            if p["id"] in self.vidx:
                pool[p["mr"]].append(self.vidx[p["id"]])
        out = {}
        for mr, d in published.items():
            size = int(np.median([len(v) for v in d.values()]))
            rng = np.random.default_rng(seed_of("robustness", self.name, mr))
            pl = np.array(pool[mr])
            size = min(size, len(pl))
            out[mr] = {i + 1: np.sort(rng.choice(pl, size=size, replace=False)) for i in range(N_RESAMPLED)}
        return out


def check_expected(pkg: Package, pub: dict) -> dict:
    rows = pkg.expected["rows"]
    bad, n = [], 0
    for r in rows:
        idx = pub.get(r["mr"], {}).get(r["suite"])
        if idx is None:
            bad.append((r["mr"], r["suite"], "suite missing"))
            continue
        v = pkg.suite_values(idx)
        n += 1
        if len(idx) != r["valid_pairs"]:
            bad.append((r["mr"], r["suite"], "valid_pairs", len(idx), r["valid_pairs"]))
        for k in METRICS + ["killed"]:
            if k in r and r[k] is not None and not math.isclose(v[k], r[k], rel_tol=0, abs_tol=1e-9):
                bad.append((r["mr"], r["suite"], k, v[k], r[k]))
        if "ms" in r and not math.isclose(v["ms_all"], r["ms"], abs_tol=1e-9):
            bad.append((r["mr"], r["suite"], "ms", v["ms_all"], r["ms"]))
    return {"rows_checked": n, "mismatches": bad[:20], "n_mismatches": len(bad)}


def tau(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = ~(np.isnan(x) | np.isnan(y))
    x, y = x[ok], y[ok]
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return math.nan
    return float(kendalltau(x, y, variant="b").statistic)


def analyse(path: str) -> dict:
    pkg = Package(path)
    pkg.coverage_bits()
    pkg.kill_bits()
    pub = pkg.suites_published()
    chk = check_expected(pkg, pub)
    res = pkg.suites_resampled(pub)
    cells = []
    for design, suites in (("D1_published", pub), ("D2_resampled", res)):
        for mr, d in suites.items():
            vals = [pkg.suite_values(idx) for idx in d.values()]
            for g in GTS:
                if g == "ms_random":
                    for m in METRICS:
                        ts = [tau([v[m] for v in vals], [v[g][j] for v in vals]) for j in range(len(pkg.random_sets))]
                        ts = [t for t in ts if not math.isnan(t)]
                        cells.append({"subject": pkg.name, "design": design, "mr": mr, "gt": g, "metric": m,
                                      "tau": float(np.mean(ts)) if ts else math.nan, "n_suites": len(vals)})
                    continue
                gy = [v[g] for v in vals]
                for m in METRICS:
                    cells.append({"subject": pkg.name, "design": design, "mr": mr, "gt": g, "metric": m,
                                  "tau": tau([v[m] for v in vals], gy), "n_suites": len(vals),
                                  "gt_distinct": len({round(y, 12) for y in gy if not math.isnan(y)}),
                                  "metric_distinct": len({round(v[m], 12) for v in vals})})
    ops = Counter(pkg.ops)
    info = {
        "subject": pkg.name,
        "pairs": len(pkg.pairs), "valid_pairs": len(pkg.valid),
        "mutants_run": len(pkg.mids), "killable": int(pkg.killable.sum()), "subsuming": len(pkg.subs),
        "dominant_share": round(sum(ops[o] for o in DOMINANT) / max(1, len(pkg.mids)), 3),
        "dominant_share_killable": round(float((~pkg.no_dom & pkg.killable).sum() / max(1, pkg.killable.sum())), 3),
        "subsuming_ops": dict(Counter(pkg.ops[i] for i in pkg.subs).most_common()),
        "families_killable": dict(Counter(f for f, k in zip(pkg.fam, pkg.killable) if k)),
        "faults": len(pkg.faults), "faults_detected": int(pkg.F.any(axis=1).sum()) if len(pkg.F) else 0,
        "kill_and_crash_mutants": int((pkg.K & pkg.C).any(axis=1).sum()),
        "expected_check": chk,
    }
    return {"info": info, "cells": cells}


def aggregate(cells: list[dict]) -> list[dict]:
    rows = []
    by = defaultdict(list)
    for c in cells:
        by[(c["design"], c["gt"], c["metric"])].append(c)
    for (design, g, m), cs in sorted(by.items()):
        t = np.array([c["tau"] for c in cs], float)
        t = t[~np.isnan(t)]
        ci = (math.nan, math.nan)
        if len(t) >= 5 and np.ptp(t) > 0:
            b = bootstrap((t,), np.mean, n_resamples=2000, method="percentile", random_state=seed_of(design, g, m))
            ci = (float(b.confidence_interval.low), float(b.confidence_interval.high))
        rows.append({"design": design, "gt": g, "metric": m, "cells": len(cs), "cells_defined": int(len(t)),
                     "mean_tau": float(t.mean()) if len(t) else math.nan, "ci_low": ci[0], "ci_high": ci[1],
                     "median_tau": float(np.median(t)) if len(t) else math.nan,
                     "share_positive": float((t > 0).mean()) if len(t) else math.nan})
    return rows


def paired(cells: list[dict], a: str = "mc_line", others=("line", "branch")) -> list[dict]:
    """Mean of tau(a) - tau(b) over (subject, design, mr) cells where both are defined, per ground truth, with a bootstrap CI.

    Answers: does the advantage of metric a over b survive when the ground truth changes?"""
    idx = {(c["subject"], c["design"], c["mr"], c["gt"], c["metric"]): c["tau"] for c in cells}
    keys = {(c["subject"], c["design"], c["mr"]) for c in cells}
    rows = []
    for design in sorted({k[1] for k in keys}):
        for g in GTS:
            for b in others:
                d = np.array([idx[(s, de, mr, g, a)] - idx[(s, de, mr, g, b)] for (s, de, mr) in keys if de == design
                              and not math.isnan(idx[(s, de, mr, g, a)]) and not math.isnan(idx[(s, de, mr, g, b)])])
                ci = (math.nan, math.nan)
                if len(d) >= 5 and np.ptp(d) > 0:
                    bs = bootstrap((d,), np.mean, n_resamples=5000, method="percentile", random_state=seed_of("paired", design, g, b))
                    ci = (float(bs.confidence_interval.low), float(bs.confidence_interval.high))
                rows.append({"design": design, "gt": g, "a": a, "b": b, "cells": int(len(d)),
                             "mean_diff": float(d.mean()) if len(d) else math.nan, "ci_low": ci[0], "ci_high": ci[1],
                             "share_a_better": float((d > 0).mean()) if len(d) else math.nan})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("packages", nargs="+")
    ap.add_argument("--out", default="experiments/outputs/robustness")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    infos, cells = [], []
    for p in a.packages:
        r = analyse(p)
        infos.append(r["info"])
        cells += r["cells"]
        i = r["info"]
        print(f"{i['subject']:12s} valid {i['valid_pairs']:5d} mut {i['mutants_run']:4d} killable {i['killable']:4d} "
              f"subsuming {i['subsuming']:4d} dominant {i['dominant_share']:.2f} faults {i['faults_detected']}/{i['faults']} "
              f"expected-check {i['expected_check']['rows_checked']} rows, {i['expected_check']['n_mismatches']} mismatches", flush=True)
    agg = aggregate(cells)
    json.dump({"subjects": infos, "aggregate": agg, "paired": paired(cells)}, open(os.path.join(a.out, "summary.json"), "w"), indent=1)
    with open(os.path.join(a.out, "cells.jsonl"), "w") as f:
        for c in cells:
            f.write(json.dumps(c) + "\n")


if __name__ == "__main__":
    main()
