#!/usr/bin/env python3
"""Paper-claim checks on a packaged subject (format of analysis.py).
(1) Cao, Zhou, Chen QSIC 2013: per faulty program (here: killable mutant), Pearson r across MRs between the MR's
    failure-detection rate (violating pairs / clean pairs of the MR) and the MR's mean distance between the source and
    follow-up execution profiles: BCMD (branches covered by exactly one side) and SCMD (statements, same).
    Deviation: profiles come from the original program (Cao: from the faulty version).
(2) Ba et al. 2026 (Metamorphic Coverage): sensitivity = coefficient of variation (std/mean) of MC vs line coverage over
    random suites (k pairs, within one MR); Ba report CV 0.24 (MC) vs 0.06 (line).
Usage: paper_checks.py DATA_DIR [K]"""
import json, os, random, sys
import numpy as np

D = sys.argv[1]
K = int(sys.argv[2]) if len(sys.argv) > 2 else 25
pairs = json.load(open(os.path.join(D, "pairs.json")))
clean = json.load(open(os.path.join(D, "clean.json")))
z = np.load(os.path.join(D, "elements.npz"))
meta = json.load(open(os.path.join(D, "elements_meta.json")))
valid = [p for p in pairs if clean[str(p["id"])]["status"] == "pass"]
mrs = sorted({p["mr"] for p in valid})
by_mr = {m: [p["id"] for p in valid if p["mr"] == m] for m in mrs}


def xor(pid, kind):
    a, b = z[f"{pid}_a_{kind}"], z[f"{pid}_b_{kind}"]
    return np.setxor1d(a, b)


dist = {kind: {m: float(np.mean([len(xor(p, kind)) for p in by_mr[m]])) for m in mrs} for kind in ("branch", "line")}
muts = [json.load(open(os.path.join(D, "mutants", f))) for f in os.listdir(os.path.join(D, "mutants"))]
for m in muts:
    m["kills"] = m.get("kills", m.get("killed", []))  # rq2/data raw format uses "killed"
killable = [m for m in muts if m["kills"]]
res = {"mrs": mrs, "mean_BCMD": dist["branch"], "mean_SCMD": dist["line"], "n_killable": len(killable)}
for kind, name in (("branch", "BCMD"), ("line", "SCMD")):
    x = np.array([dist[kind][m] for m in mrs])
    rs, pooled_x, pooled_y = [], [], []
    for m in killable:
        ks = set(m["kills"])
        y = np.array([sum(1 for p in by_mr[mr] if p in ks) / len(by_mr[mr]) for mr in mrs])
        pooled_x += list(x); pooled_y += list(y)
        if y.std() > 0 and x.std() > 0:
            rs.append(float(np.corrcoef(x, y)[0, 1]))
    res[f"r_{name}_mean_over_mutants"] = float(np.mean(rs)) if rs else None
    res[f"r_{name}_n_mutants"] = len(rs)
    res[f"r_{name}_share_positive"] = float(np.mean([r > 0 for r in rs])) if rs else None
    res[f"r_{name}_pooled"] = float(np.corrcoef(pooled_x, pooled_y)[0, 1]) if np.std(pooled_y) > 0 else None

# (2) sensitivity: CV over random within-MR suites of K pairs
rng = random.Random(7)
nl = meta["n_line"]
cov, mc = [], []
for m in mrs:
    for _ in range(250):
        S = rng.sample(by_mr[m], min(K, len(by_mr[m])))
        cov.append(len(np.unique(np.concatenate([np.concatenate([z[f"{p}_a_line"], z[f"{p}_b_line"]]) for p in S]))) / nl)
        mc.append(len(np.unique(np.concatenate([xor(p, "line") for p in S]))) / nl)
cv = lambda v: float(np.std(v) / np.mean(v)) if np.mean(v) > 0 else None
res["CV_line_cov"], res["CV_MC_line"] = cv(cov), cv(mc)
res["mean_line_cov"], res["mean_MC_line"] = float(np.mean(cov)), float(np.mean(mc))
print(json.dumps(res, indent=1))
try:
    json.dump(res, open(os.path.join(D, "paper_checks.json"), "w"), indent=1)
except OSError:
    pass  # read-only data dir (large-tier data): printed only
