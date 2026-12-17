#!/usr/bin/env python3
"""
Follow-up of the TV2 analysis for the lecturer's second review (10/12/2026). Three parts, all on the outputs of
run_tv2_meta_eval.py / analyze_tv2_rq1_rq2.py / analyze_tv2_rq3_mh.py:

1. Why Table IV (Team 2, full_v1) and Table V (TV2) give different sizes for the advantage of MC_line over C_line at k = 100
   (pooled 0.08 against 0.17). The TV2 estimate is changed one design choice at a time towards Table IV:
   (a) Table V as published; (b) without tcas, where C_line is constant (Table IV leaves tcas out of C_line);
   (c) all-MR suites drawn uniformly from the valid pairs instead of Dirichlet MR shares; (d) the difference of two pooled tau
   (Fisher z, DerSimonian-Laird, as Table IV) instead of a pooled paired delta; (e) Table IV itself.
2. Power of the pooled delta tau: minimum detectable effect (MDE) at 80% power for the Hartung-Knapp t test (df = n - 1),
   unadjusted alpha = 0.05 and the first Holm step alpha = 0.05 / 17; and how much the pooled CI widens when the
   within-system bootstrap SE is inflated (suites drawn from one pool overlap, so the bootstrap SE is optimistic).
3. RQ3 moderators: random-effects meta-regression (DerSimonian-Laird residual tau^2, Knapp-Hartung t test) of the per-system
   delta tau of MC_line (Cross-MR, k = 100) on one system characteristic at a time: share of pairs whose two sides run the same
   lines, share of valid mutants reached, share of killed mutants killed only in crash cells, number of MRs, log10 LOC,
   LARGE tier. Holm over the moderators. Rule of the review: a CI that contains 0 means "not explained by that variable".

Run from code/:
    python experiments/analyze_tv2_followup.py [experiments/outputs/tv2_eval_v5] [--boot 1000] [--jobs 8]
Writes tables/FU_decomposition.csv, FU_power.csv, FU_se_inflation.csv, FU_moderators.csv, FU_moderator_data.csv and FU_summary.txt.
"""
import argparse
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import optimize, stats
from statsmodels.stats.meta_analysis import combine_effects

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_tv2_rq1_rq2 import BASE, METRICS, one_combo, pool  # noqa: E402
from mteval.inference.holm import holm_adjusted_pvalues  # noqa: E402

HERE = Path(__file__).resolve().parent
TABLE4 = HERE / "full_v1/results/meta"
PUBLISHED = ["MC_line", "MC_branch", "MC_func", "SCMD", "BCMD", "SFMD", "BFMD", "SFHD", "BFHD"]  # Ba et al. 2026, Cao et al. 2013
N_HOLM = len(METRICS)  # Holm family of Table V: every measure of the TV2 analysis


# ------------------------------------------------------------------ 1. Table IV vs Table V
def pooled_tau_fisher(taus, n):
    """Pooled Kendall tau as Table IV computes it: Fisher z with variance 1/(n - 3), DerSimonian-Laird."""
    z = np.arctanh(np.clip(taus, -0.999, 0.999))
    res = combine_effects(z, np.full(len(z), 1.0 / (n - 3)), method_re="dl")
    return float(np.tanh(res.summary_frame().loc["random effect", "eff"]))


def decomposition(inp, sub_x, sub_xu):
    meta = pd.read_csv(inp / "meta.csv")
    rows = []
    a = pool(sub_x)
    rows.append({"step": "a", "label": "Table V: Dirichlet, 11 systems, pooled paired delta (HKSJ)", "n": a["n_subjects"], "delta": a["pooled"],
                 "ci_lo": a["ci_lo"], "ci_hi": a["ci_hi"]})
    b = pool(sub_x[sub_x.subject != "tcas"])
    rows.append({"step": "b", "label": "  without tcas (C_line constant there)", "n": b["n_subjects"], "delta": b["pooled"], "ci_lo": b["ci_lo"], "ci_hi": b["ci_hi"]})
    c = pool(sub_xu[sub_xu.subject != "tcas"])
    rows.append({"step": "c", "label": "  all-MR suites drawn uniformly instead of Dirichlet shares", "n": c["n_subjects"], "delta": c["pooled"],
                 "ci_lo": c["ci_lo"], "ci_hi": c["ci_hi"]})
    m = meta[(meta.k == 100) & (meta.scenario == "X:all") & (meta.subject != "tcas")]
    t = m.groupby(["subject", "metric"]).kendall_tau.mean().unstack()
    n = int(json.loads((inp / "run_info.json").read_text())["params"]["suites"]) * 2
    d = pooled_tau_fisher(t["MC_line"].to_numpy(), n) - pooled_tau_fisher(t[BASE].to_numpy(), n)
    rows.append({"step": "d", "label": "  difference of two pooled tau (Fisher z, DL) as Table IV", "n": len(t), "delta": d, "ci_lo": np.nan, "ci_hi": np.nan})
    P4 = pd.read_csv(TABLE4 / "table4_pooled.csv")
    p4 = P4[P4.k == 100].set_index("metric").pooled_tau
    rows.append({"step": "e", "label": "Table IV (Team 2): pooled tau(MC_line) - pooled tau(C_line)", "n": 11, "delta": float(p4["MC_line"] - p4[BASE]),
                 "ci_lo": np.nan, "ci_hi": np.nan})
    # per-system tau of the two analyses on the common systems
    T4 = pd.read_csv(TABLE4 / "table4_rq1.csv")
    t4 = T4[(T4.k == 100) & T4.metric.isin(["MC_line", BASE])].pivot(index="subject", columns="metric", values="tau")
    tv = sub_x.set_index("subject")[["tau", "tau_base"]]
    common = t4.dropna().index.intersection(tv.index)
    gap_mc = float((tv.loc[common, "tau"] - t4.loc[common, "MC_line"]).mean())
    gap_cl = float((tv.loc[common, "tau_base"] - t4.loc[common, BASE]).mean())
    return pd.DataFrame(rows), {"gap_mc": gap_mc, "gap_cline": gap_cl, "n_common": len(common)}


# ------------------------------------------------------------------ 2. power and SE inflation
def power_t(delta, se, df, alpha):
    tc = stats.t.ppf(1 - alpha / 2, df)
    nc = delta / se
    p = float(stats.nct.sf(tc, df, nc) + stats.nct.cdf(-tc, df, nc))
    return 1.0 if np.isnan(p) and nc > tc else p  # scipy's nct returns NaN far in the tail, where the power is 1


def mde(se, df, alpha, power=0.8):
    if not np.isfinite(se) or se <= 0:
        return np.nan
    return float(optimize.brentq(lambda d: power_t(d, se, df, alpha) - power, 1e-9, 15 * se))


def power_table(pooled):
    rows = []
    for _, r in pooled.iterrows():
        df = int(r.n_subjects) - 1
        se = (r.ci_hi - r.pooled) / stats.t.ppf(0.975, df)  # the HKSJ SE behind the published CI
        rows.append({"k": r.k, "design": r.design, "metric": r.metric, "n_subjects": int(r.n_subjects), "pooled": r.pooled, "se_hk": se,
                     "mde_alpha05": mde(se, df, 0.05), "mde_holm": mde(se, df, 0.05 / N_HOLM),
                     "power_at_estimate_holm": power_t(abs(r.pooled), se, df, 0.05 / N_HOLM)})
    return pd.DataFrame(rows)


def se_inflation(sub):
    rows = []
    for f in (1, 2, 3, 5):
        p = pool(sub.assign(se=sub.se * f))
        rows.append({"se_factor": f, "pooled": p["pooled"], "ci_lo": p["ci_lo"], "ci_hi": p["ci_hi"], "I2": p["I2"]})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ 3. moderators
def moderator_data(inp):
    """One row per system: the candidate characteristics of the review (computed from the packages)."""
    from mteval.core.subject import Subject
    info = json.loads((inp / "run_info.json").read_text())["subjects"]
    mh = pd.read_csv(inp / "tables/RQ3_mh_subject.csv").set_index("subject")
    cat = json.loads((HERE.parent / "mteval/data/catalog.json").read_text())["subjects"]
    rows, opsets = [], {}
    for sid, si in info.items():
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            s = Subject(sid)
        tel = s.telemetry
        valid = np.asarray(tel["mutant_valid"], bool)
        reached = np.asarray(tel["mutant_reached"], bool)
        k_any = np.asarray(tel["kill_matrix"], bool).any(axis=1) & valid
        k_strict = np.asarray(tel["kill_matrix_strict"], bool).any(axis=1) & valid
        recs = json.loads((s.path / "mutants_all.json").read_text())
        recs = recs if isinstance(recs, list) else recs.get("mutants", [])
        opsets[sid] = frozenset(r.get("op") for r in recs)
        rows.append({"subject": sid, "share_identical_sides": float(mh.loc[sid, "share_pairs_identical_arms"]),
                     "share_reached": float((reached & valid).sum() / valid.sum()),
                     "share_crash_only_kills": float((k_any & ~k_strict).sum() / max(1, k_any.sum())),
                     "n_mrs": len(si["mrs"]), "log10_loc": float(np.log10(cat[sid]["loc"])),
                     "tier_large": int(sid in ("sqlite", "duckdb", "z3")), "n_operators": len(opsets[sid])})
    large = [opsets[s] for s in ("sqlite", "duckdb", "z3") if s in opsets]
    same_large_ops = bool(large) and all(o == large[0] for o in large)
    return pd.DataFrame(rows), same_large_ops


def meta_regression(y, v, x):
    """Random-effects meta-regression with one moderator: DL residual tau^2, Knapp-Hartung SE (statsmodels WLS scale), t(k - 2)."""
    X = sm.add_constant(np.asarray(x, float))
    k, p = X.shape
    w0 = 1.0 / v
    fe = sm.WLS(y, X, weights=w0).fit()
    q = float(np.sum(w0 * fe.resid ** 2))
    W = np.diag(w0)
    xtwx_inv = np.linalg.inv(X.T @ W @ X)
    denom = np.trace(W) - np.trace(xtwx_inv @ X.T @ W @ W @ X)
    tau2 = max(0.0, (q - (k - p)) / denom)
    fit = sm.WLS(y, X, weights=1.0 / (v + tau2)).fit()
    ci = fit.conf_int(0.05)
    return {"coef": float(fit.params[1]), "ci_lo": float(ci[1, 0]), "ci_hi": float(ci[1, 1]), "p": float(fit.pvalues[1]), "tau2_resid": tau2,
            "q_resid": q, "n": k}


MODS = {"share_identical_sides": "share of pairs whose two sides run the same lines", "share_reached": "share of valid mutants reached",
        "share_crash_only_kills": "share of killed mutants killed only with a crash", "n_mrs": "number of MRs",
        "log10_loc": "log10 LOC", "tier_large": "LARGE tier (SQLite, DuckDB, Z3)"}


def moderators(sub, mods):
    d = sub.merge(mods, on="subject")
    rows = []
    for col, label in MODS.items():
        r = meta_regression(d.dtau.to_numpy(), (d.se ** 2).to_numpy(), d[col].to_numpy())
        rows.append({"moderator": col, "label": label, **r})
    R = pd.DataFrame(rows)
    R["p_holm"] = holm_adjusted_pvalues(R.p.tolist())
    R["explains"] = ~((R.ci_lo <= 0) & (R.ci_hi >= 0))
    return R


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inp", type=Path, nargs="?", default=Path("experiments/outputs/tv2_eval_v5"))
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    out = a.inp / "tables"
    dsub = pd.read_csv(out / "RQ1_delta_subject.csv")
    pooled = pd.read_csv(out / "RQ1_delta_pooled.csv")

    # the all-MR uniform design (XU) for the decomposition: same bootstrap as Table V
    suites = pd.read_csv(a.inp / "suites.csv.gz")
    suites = suites[suites.metric.isin(["MC_line", BASE]) & (suites.k == 100) & (suites.scenario == "X:all")]
    jobs = []
    for sid, g in suites.groupby("subject"):
        wide = g.pivot_table(index=["scenario", "seed", "suite"], columns="metric", values="score").reset_index()
        gt = g[g.metric == BASE].set_index(["scenario", "seed", "suite"])["gt"]
        wide["gt"] = gt.reindex(pd.MultiIndex.from_frame(wide[["scenario", "seed", "suite"]])).to_numpy()
        jobs.append((sid, 100, "XU", wide, a.boot, a.seed))
    with ProcessPoolExecutor(max_workers=a.jobs) as ex:
        xu = pd.DataFrame([r for rows in ex.map(one_combo, jobs) for r in rows])
    sub_x = dsub[(dsub.k == 100) & (dsub.design == "X") & (dsub.metric == "MC_line")]
    D, gaps = decomposition(a.inp, sub_x, xu[xu.metric == "MC_line"])
    D.to_csv(out / "FU_decomposition.csv", index=False)

    PW = power_table(pooled)
    PW.to_csv(out / "FU_power.csv", index=False)
    SI = se_inflation(sub_x)
    SI.to_csv(out / "FU_se_inflation.csv", index=False)

    mods, same_ops = moderator_data(a.inp)
    mods.to_csv(out / "FU_moderator_data.csv", index=False)
    M = moderators(sub_x, mods)
    M2 = moderators(dsub[(dsub.k == 25) & (dsub.design == "X") & (dsub.metric == "MC_line")], mods).assign(k=25)
    M3 = moderators(sub_x[sub_x.subject != "tcas"], mods).assign(k=100, variant="without tcas")  # C_line is constant on tcas
    MO = pd.concat([M.assign(k=100, variant="all"), M2.assign(variant="all"), M3])
    MO.to_csv(out / "FU_moderators.csv", index=False)

    pd.set_option("display.width", 220)
    with open(out / "FU_summary.txt", "w", encoding="utf8") as f:
        f.write("== 1. Table IV vs Table V, MC_line - C_line, k = 100\n" + D.round(3).to_string(index=False) + "\n")
        f.write(f"mean per-system gap (Table V - Table IV) on {gaps['n_common']} common systems: tau(MC_line) {gaps['gap_mc']:+.3f}, tau(C_line) {gaps['gap_cline']:+.3f}\n\n")
        f.write("== 2a. power (HKSJ t test, df = n - 1; MDE at 80% power)\n")
        f.write(PW[PW.metric.isin(PUBLISHED)].round(3).to_string(index=False) + "\n\n")
        f.write("== 2b. MC_line, Cross-MR, k = 100: pooled CI when the within-system SE is inflated\n" + SI.round(3).to_string(index=False) + "\n\n")
        f.write(f"== 3. moderators (outcome: delta tau of MC_line, Cross-MR); LARGE packages share one Mull operator set: {same_ops}\n")
        f.write(MO.round(3).to_string(index=False) + "\n\n")
        f.write(mods.round(3).to_string(index=False) + "\n")
    print(open(out / "FU_summary.txt", encoding="utf8").read())


if __name__ == "__main__":
    main()
