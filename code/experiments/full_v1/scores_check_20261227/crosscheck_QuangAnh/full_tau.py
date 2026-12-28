"""All published tau_b values recomputed from the score files; Z3 (m = 3) from z3_scores_96. Read-only.

    python -I full_tau.py <drive folder> <full_v1/results dir of origin/main> <out csv>
"""
import csv, math, sys, warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kendalltau

warnings.filterwarnings("ignore")
DRIVE, RESULTS, OUT = map(Path, sys.argv[1:4])
TOL = 1e-6


def load(path):
    return pd.read_csv(path)


def tau(x, y):
    if len(x) < 5 or not (np.isfinite(x).all() and np.isfinite(y).all()) or np.ptp(x) <= 1e-12 or np.ptp(y) <= 1e-12:
        return math.nan
    return float(kendalltau(x, y).statistic)


def same(a, b):
    return (math.isnan(a) and math.isnan(b)) or abs(a - b) < TOL


pub = pd.read_csv(RESULTS / "meta" / "tau_all.csv")
rows, cache = [], {}
for (s, seed, k, m), g in pub.groupby(["subject", "seed", "k", "m"]):
    rel = f"{s}/s{seed}_k{k}_m{m}.csv.gz"
    variants = {"scores": DRIVE / "scores" / rel}
    if s == "z3" and m == 3:
        variants["z3_scores_96"] = DRIVE / "z3_scores_96" / rel
    for source, path in variants.items():
        df = load(path)
        for r in g.itertuples():
            if r.metric in df.columns:
                v = tau(df[r.metric].to_numpy(float), df[r.gt].to_numpy(float))
                rows.append((s, m, source, "per_seed", same(v, r.tau)))
t4 = pd.read_csv(RESULTS / "meta" / "table4_rq1.csv")
for (s, k), g in t4.groupby(["subject", "k"]):
    m = 6 if s in ("duckdb", "grep", "sqlite") else 3
    for source in (("scores", "z3_scores_96") if s == "z3" else ("scores",)):
        df = pd.concat([load(DRIVE / source / f"{s}/s{seed}_k{k}_m{m}.csv.gz") for seed in (42, 1337, 2026)])
        for r in g.itertuples():
            if r.metric in df.columns:
                v = tau(df[r.metric].to_numpy(float), df["MS_mt_rel_strict"].to_numpy(float))
                rows.append((s, m, source, f"pooled_k{k}", same(v, r.tau)))
res = pd.DataFrame(rows, columns=["subject", "m", "source", "level", "match"])
res["group"] = np.where(res.subject != "z3", "other ten", np.where(res.m == 3, "z3 m=3", "z3 m=1,2"))
res.groupby(["level", "group", "source"])["match"].agg(values="size", matching="sum").reset_index().to_csv(OUT, index=False)
print(pd.read_csv(OUT).to_string(index=False))

# columns of z3_scores_96 that differ from the server copy
diff = set()
for p in sorted((DRIVE / "z3_scores_96" / "z3").glob("*.csv.gz")):
    a, b = load(p), load(DRIVE / "scores" / "z3" / p.name)
    for c in a.columns:
        if c not in b.columns or not a[c].equals(b[c]):
            diff.add(c)
print("z3 columns differing from server copy:", sorted(diff))
