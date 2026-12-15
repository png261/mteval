#!/usr/bin/env python3
"""
Recompute the pooled numbers of the paper's TV2 tables from the per-system CSV files committed in results/tables, and compare them
with the committed pooled CSV files. Needs no data package and runs in seconds. Run from code/:

    python experiments/tv2_v5/check_tables.py

Checks: Table V (pooled delta tau, Hartung-Knapp CI, Holm, decision; RQ1_delta_pooled.csv from RQ1_delta_subject.csv), the MDE column
(FU_power.csv), the pooled Mantel-Haenszel OR (RQ3_mh_pooled.csv from RQ3_mh_subject.csv) and Table VIII (FU_moderators.csv from
RQ1_delta_subject.csv and FU_moderator_data.csv). Exits with status 1 on any mismatch.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.meta_analysis import combine_effects

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from analyze_tv2_followup import N_HOLM, mde, moderators  # noqa: E402
from analyze_tv2_rq1_rq2 import decide, pool  # noqa: E402
from mteval.inference.holm import holm_adjusted_pvalues  # noqa: E402

T = HERE / "results/tables"
TOL = 1e-9
bad = []


def same(name, a, b, tol=TOL):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ok = a.shape == b.shape and np.allclose(a, b, atol=tol, equal_nan=True)
    print(f"  {'ok ' if ok else 'BAD'} {name}" + ("" if ok else f": max diff {np.nanmax(np.abs(a - b)):.3g}"))
    if not ok:
        bad.append(name)


print("Table V: pooled delta tau from the per-system bootstrap estimates")
sub = pd.read_csv(T / "RQ1_delta_subject.csv")
pub = pd.read_csv(T / "RQ1_delta_pooled.csv")
rows = []
for (k, design, metric), g in sub.groupby(["k", "design", "metric"]):
    if design not in ("X", "W", "WMR"):
        continue
    p = pool(g)
    if p:
        rows.append({"k": k, "design": design, "metric": metric, **p})
P = pd.DataFrame(rows)
P["p_holm"] = np.nan
for _, idx in P.groupby(["k", "design"]).groups.items():
    P.loc[idx, "p_holm"] = holm_adjusted_pvalues(P.loc[idx, "p"].fillna(1.0).tolist())
P["decision"] = [decide(lo, hi, ph) for lo, hi, ph in zip(P.ci_lo, P.ci_hi, P.p_holm)]
m = P.merge(pub, on=["k", "design", "metric"], suffixes=("", "_pub"))
print(f"  {len(m)}/{len(pub)} rows matched")
for c in ("pooled", "ci_lo", "ci_hi", "p", "p_holm", "I2", "n_pos"):
    same(c, m[c], m[c + "_pub"])
dec_ok = (m.decision == m.decision_pub).all()
print(f"  {'ok ' if dec_ok else 'BAD'} decision labels; Holm-significant comparisons: {int((m.p_holm < 0.05).sum())}/{len(m)}")
if not dec_ok or len(m) != len(pub):
    bad.append("decision")

print("MDE column (80% power, Hartung-Knapp t test)")
pw = pd.read_csv(T / "FU_power.csv").merge(pub, on=["k", "design", "metric"])
se = (pw.ci_hi - pw.pooled_y) / stats.t.ppf(0.975, pw.n_subjects_y - 1)
same("se", se, pw.se_hk)
same("mde_holm", [mde(s, n - 1, 0.05 / N_HOLM) for s, n in zip(se, pw.n_subjects_y)], pw.mde_holm, 1e-6)
same("mde_alpha05", [mde(s, n - 1, 0.05) for s, n in zip(se, pw.n_subjects_y)], pw.mde_alpha05, 1e-6)

print("Pooled Mantel-Haenszel odds ratio (random effects on log OR, bootstrap SE, Hartung-Knapp)")
mh = pd.read_csv(T / "RQ3_mh_subject.csv").dropna(subset=["or"])
mh = mh[mh.boot_se_logor > 0]
res = combine_effects(np.log(mh["or"].to_numpy()), (mh.boot_se_logor ** 2).to_numpy(), method_re="dl").summary_frame()
eff, se_hk, df = res.loc["random effect", "eff"], res.loc["random effect wls", "sd_eff"], len(mh) - 1
mp = pd.read_csv(T / "RQ3_mh_pooled.csv").iloc[0]
tc = stats.t.ppf(0.975, df)
same("OR, CI", [np.exp(eff), np.exp(eff - tc * se_hk), np.exp(eff + tc * se_hk)], [mp["or"], mp.ci_lo, mp.ci_hi])

print("Table VIII: meta-regression on system characteristics")
mods = pd.read_csv(T / "FU_moderator_data.csv")
mo = pd.read_csv(T / "FU_moderators.csv")
for k, variant, sel in ((100, "all", lambda d: d), (25, "all", lambda d: d), (100, "without tcas", lambda d: d[d.subject != "tcas"])):
    s = sel(sub[(sub.k == k) & (sub.design == "X") & (sub.metric == "MC_line")])
    R = moderators(s, mods).merge(mo[(mo.k == k) & (mo.variant == variant)], on="moderator", suffixes=("", "_pub"))
    same(f"k={k}, {variant}: coef, CI, p", R[["coef", "ci_lo", "ci_hi", "p"]].to_numpy(), R[["coef_pub", "ci_lo_pub", "ci_hi_pub", "p_pub"]].to_numpy())

print("all checks passed" if not bad else f"MISMATCH: {bad}")
sys.exit(1 if bad else 0)
