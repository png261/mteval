#!/usr/bin/env python3
"""
RQ1 and RQ2 of the TV2 evaluation as the lecturer's feedback (07/12/2026) specifies them.

RQ1 (validity, k fixed): is a TV2 criterion better than line coverage at predicting MS_mt?
    Per subject, k and design: delta_tau = tau(metric, MS_mt) - tau(C_line, MS_mt) with a paired percentile bootstrap
    over suites (the same resampled suites for the metric and C_line). Across subjects: random-effects meta-analysis
    (statsmodels combine_effects, DerSimonian-Laird weights; CI with the Hartung-Knapp-Sidik-Jonkman correction, which is the
    safer choice with ~11 subjects), Holm over the metrics (mteval.inference.holm). Decision rule fixed in advance:
        CI inside [-0.05, +0.05]  -> "no better than C_line" (equivalence: the hypothesis is rejected)
        CI lower bound > +0.05 (and Holm p < 0.05)  -> "better";  CI upper bound < -0.05 (and Holm p < 0.05) -> "worse";
        otherwise "inconclusive".
    Designs: X = Cross-MR (Dirichlet mix), W = Within-MR pooled over the single-MR suites (the week-2 report),
    WMR = Within-MR, tau computed inside each MR and averaged (no between-MR effect).

RQ2 (generalisation): tau (and delta_tau) of a metric on every (subject, scenario, k, seed) cell against the number of MRs m
    in the scenario, the suite size k and the program size (log10 LOC), with a random intercept per subject
    (statsmodels MixedLM). "Stable" if the 95% CI of a coefficient contains 0.

Run from code/ after run_tv2_meta_eval.py (with C_line) and merge_tv2_runs.py:
    python experiments/analyze_tv2_rq1_rq2.py experiments/outputs/tv2_eval_v5 [--boot 500]
Writes tables/RQ1_delta_subject.csv, RQ1_delta_pooled.csv, RQ2_regression.csv, RQ1_RQ2_summary.txt next to the input.
"""
import argparse
import json
import warnings
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.meta_analysis import combine_effects
import statsmodels.formula.api as smf

from mteval.inference.holm import holm_adjusted_pvalues

BASE = "C_line"
EQ = 0.05
METRICS = ["MC_line", "MC_branch", "MC_func", "MC_perMR", "MC_pairmean", "C_diff_entropy", "C_pair", "C_sub",
           "BCMD", "SCMD", "SFHD", "SFMD", "BFHD", "BFMD", "ED_cosine", "ED_jaccard", "ED_weighted"]  # C_diff = MC_line, dropped
DESIGNS = ("X", "W", "WMR")


def tau(a, b):
    t = stats.kendalltau(a, b).statistic
    return 0.0 if np.isnan(t) else float(t)  # constant score or constant ground truth: no association (as the meta-metrics do)


def groups_for(df, design):
    """df: suites of one (subject, k) in wide form; returns a list of index arrays (units sharing a tau)."""
    if design == "X":
        return [np.flatnonzero((df.scenario == "X:dirichlet").to_numpy())]
    if design == "XU":  # all MRs, pairs drawn uniformly from the valid pairs of every MR (no Dirichlet shares)
        return [np.flatnonzero((df.scenario == "X:all").to_numpy())]
    single = df.scenario.str.startswith("M1:")
    if design == "W":
        return [np.flatnonzero(single.to_numpy())]
    return [np.flatnonzero((df.scenario == sc).to_numpy()) for sc in sorted(df.scenario[single].unique())]


def one_combo(args):
    sid, k, design, wide, boot, seed = args
    df = wide
    groups = groups_for(df, design)
    if not groups or any(len(g) < 30 for g in groups):
        return []
    gt = df["gt"].to_numpy()
    sc = {m: df[m].to_numpy() for m in METRICS + [BASE] if m in df}
    if BASE not in sc:
        return []
    est = {m: np.mean([tau(sc[m][g], gt[g]) for g in groups]) for m in sc}
    rng = np.random.default_rng([seed, k, zlib_crc(sid + design)])
    dt = {m: np.empty(boot) for m in METRICS if m in sc}
    for b in range(boot):
        taus = {m: [] for m in sc}
        for g in groups:
            pick = g[rng.integers(0, len(g), len(g))]
            for m in sc:
                taus[m].append(tau(sc[m][pick], gt[pick]))
        base_b = np.mean(taus[BASE])
        for m in dt:
            dt[m][b] = np.mean(taus[m]) - base_b
    rows = []
    for m in dt:
        lo, hi = np.percentile(dt[m], [2.5, 97.5])
        rows.append({"subject": sid, "k": k, "design": design, "metric": m, "tau": est[m], "tau_base": est[BASE],
                     "dtau": est[m] - est[BASE], "se": float(np.std(dt[m], ddof=1)), "ci_lo": float(lo), "ci_hi": float(hi),
                     "n_units": int(sum(len(g) for g in groups))})
    return rows


def zlib_crc(s):
    return zlib.crc32(s.encode())


def pool(sub):
    """Random-effects pooling of delta_tau over subjects for one (k, design, metric)."""
    sub = sub[np.isfinite(sub.dtau) & (sub.se > 0)]
    k = len(sub)
    if k < 3:
        return None
    res = combine_effects(sub.dtau.to_numpy(), (sub.se ** 2).to_numpy(), method_re="dl")
    fr = res.summary_frame()
    dl, hk = fr.loc["random effect"], fr.loc["random effect wls"]
    df = k - 1
    tcrit = stats.t.ppf(0.975, df)
    se_hk = float(hk["sd_eff"])
    lo, hi = float(dl["eff"] - tcrit * se_hk), float(dl["eff"] + tcrit * se_hk)
    p = float(2 * stats.t.sf(abs(dl["eff"] / se_hk), df)) if se_hk > 0 else float("nan")
    npos = int((sub.dtau > 0).sum())
    return {"n_subjects": k, "pooled": float(dl["eff"]), "ci_dl_lo": float(dl["ci_low"]), "ci_dl_hi": float(dl["ci_upp"]),
            "ci_lo": lo, "ci_hi": hi, "p": p, "tau2": float(res.tau2), "I2": float(res.i2) if np.isfinite(res.i2) else np.nan,
            "n_pos": npos, "sign_p": float(stats.binomtest(npos, k, 0.5).pvalue)}


def decide(lo, hi, p_holm):
    """CI rule of the feedback plus Holm: a 'better/worse' verdict also needs the Holm-adjusted p < 0.05."""
    if lo > EQ:
        return "hơn C_line" if p_holm < 0.05 else "chưa kết luận (CI > +0.05 nhưng không qua Holm)"
    if hi < -EQ:
        return "kém C_line" if p_holm < 0.05 else "chưa kết luận (CI < -0.05 nhưng không qua Holm)"
    if lo >= -EQ and hi <= EQ:
        return "không hơn C_line (CI trong ±0.05)"
    return "chưa kết luận"


def regression(meta, loc, n_mr):
    """tau and delta_tau per cell against m, k, log10(LOC); random intercept per subject."""
    d = meta[~meta.scenario.eq("X:dirichlet")].copy()
    d["m"] = [n_mr[s] if sc == "X:all" else int(sc[1]) for s, sc in zip(d.subject, d.scenario)]
    d["k100"] = (d.k == 100).astype(int)
    d["logloc"] = np.log10(d.subject.map(loc).astype(float))
    wide = d.pivot_table(index=["subject", "scenario", "k", "seed", "m", "k100", "logloc"], columns="metric", values="kendall_tau").reset_index()
    rows = []
    for m in METRICS:
        if m not in wide or BASE not in wide:
            continue
        for target, y in (("tau", wide[m]), ("dtau", wide[m] - wide[BASE])):
            dd = wide.assign(y=y).dropna(subset=["y"])
            if dd.y.nunique() < 3:
                continue
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = smf.mixedlm("y ~ m + k100 + logloc", dd, groups=dd["subject"]).fit(reml=True)
            ci = fit.conf_int()
            for term in ("m", "k100", "logloc"):
                rows.append({"metric": m, "target": target, "term": term, "coef": float(fit.params[term]), "ci_lo": float(ci.loc[term, 0]),
                             "ci_hi": float(ci.loc[term, 1]), "p": float(fit.pvalues[term]), "n_cells": len(dd), "n_subjects": dd.subject.nunique(),
                             "stable": bool(ci.loc[term, 0] <= 0 <= ci.loc[term, 1])})
    return pd.DataFrame(rows)


SIR = ("tcas", "totinfo", "replace", "schedule", "schedule2", "print_tokens", "print_tokens2")
TIER = {**{s: "SIR" for s in SIR}, "grep": "grep", "sqlite": "LARGE", "duckdb": "LARGE", "z3": "LARGE"}


def regression_design(wp, meta, n_mr):
    """Feedback RQ2: tau (and delta_tau) against design (Within pooled vs Cross Dirichlet), tier, number of MRs of the subject and k.
    One row per (subject, k, seed, design); random intercept per subject."""
    w = wp[["subject", "k", "seed", "metric", "kendall_tau"]].assign(design="W")
    x = meta[meta.scenario == "X:dirichlet"][["subject", "k", "seed", "metric", "kendall_tau"]].assign(design="X")
    d = pd.concat([w, x])
    wide = d.pivot_table(index=["subject", "k", "seed", "design"], columns="metric", values="kendall_tau").reset_index()
    wide["tier"] = wide.subject.map(TIER)
    wide["m"] = wide.subject.map(n_mr)
    wide["k100"] = (wide.k == 100).astype(int)
    rows = []
    terms = {"C(design, Treatment('W'))[T.X]": "Cross (so với Within)", "C(tier, Treatment('SIR'))[T.grep]": "tier grep (so với SIR)",
             "C(tier, Treatment('SIR'))[T.LARGE]": "tier LARGE (so với SIR)", "m": "số MR của subject (mỗi MR thêm)", "k100": "k = 100 (so với 25)"}
    for m in METRICS:
        if m not in wide or BASE not in wide:
            continue
        for target, y in (("tau", wide[m]), ("dtau", wide[m] - wide[BASE])):
            dd = wide.assign(y=y).dropna(subset=["y"])
            if dd.y.nunique() < 3:
                continue
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = smf.mixedlm("y ~ C(design, Treatment('W')) + C(tier, Treatment('SIR')) + m + k100", dd, groups=dd["subject"]).fit(reml=True)
            ci = fit.conf_int()
            for term, label in terms.items():
                rows.append({"metric": m, "target": target, "term": label, "coef": float(fit.params[term]), "ci_lo": float(ci.loc[term, 0]),
                             "ci_hi": float(ci.loc[term, 1]), "p": float(fit.pvalues[term]), "n_rows": len(dd), "n_subjects": dd.subject.nunique(),
                             "stable": bool(ci.loc[term, 0] <= 0 <= ci.loc[term, 1])})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inp", type=Path)
    ap.add_argument("--boot", type=int, default=500)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    info = json.loads((a.inp / "run_info.json").read_text())["subjects"]
    out = a.inp / "tables"
    out.mkdir(exist_ok=True)
    suites = pd.read_csv(a.inp / "suites.csv.gz")
    suites = suites[suites.metric.isin(METRICS + [BASE])]
    if BASE not in set(suites.metric):
        raise SystemExit("no C_line rows: run run_tv2_meta_eval.py with --metrics C_line and merge (merge_tv2_runs.py --patch)")
    suites["unit"] = list(zip(suites.scenario, suites.seed, suites.suite))
    jobs = []
    for (sid, k), g in suites.groupby(["subject", "k"]):
        wide = g.pivot_table(index=["scenario", "seed", "suite"], columns="metric", values="score").reset_index()
        gt = g[g.metric == BASE].set_index(["scenario", "seed", "suite"])["gt"]
        wide["gt"] = gt.reindex(pd.MultiIndex.from_frame(wide[["scenario", "seed", "suite"]])).to_numpy()
        for design in DESIGNS:
            jobs.append((sid, int(k), design, wide, a.boot, a.seed))
    rows = []
    with ProcessPoolExecutor(max_workers=a.jobs) as ex:
        for r in ex.map(one_combo, jobs):
            rows += r
    sub = pd.DataFrame(rows)
    sub.to_csv(out / "RQ1_delta_subject.csv", index=False)
    pooled = []
    for (k, design, metric), g in sub.groupby(["k", "design", "metric"]):
        p = pool(g)
        if p:
            pooled.append({"k": k, "design": design, "metric": metric, **p})
    P = pd.DataFrame(pooled)
    P["p_holm"] = np.nan
    for (k, design), idx in P.groupby(["k", "design"]).groups.items():
        P.loc[idx, "p_holm"] = holm_adjusted_pvalues(P.loc[idx, "p"].fillna(1.0).tolist())
    P["decision"] = [decide(lo, hi, ph) for lo, hi, ph in zip(P.ci_lo, P.ci_hi, P.p_holm)]
    P.to_csv(out / "RQ1_delta_pooled.csv", index=False)

    meta = pd.read_csv(a.inp / "meta.csv")
    loc = {}
    cat = json.loads(Path(__file__).resolve().parents[1].joinpath("mteval/data/catalog.json").read_text())["subjects"]
    for sid in meta.subject.unique():
        loc[sid] = cat[sid]["loc"]
    R = regression(meta, loc, {sid: len(v["mrs"]) for sid, v in info.items()})
    R.to_csv(out / "RQ2_regression.csv", index=False)
    RD = regression_design(pd.read_csv(out / "W2_pooled_meta.csv"), meta, {sid: len(v["mrs"]) for sid, v in info.items()})
    RD.to_csv(out / "RQ2_regression_design.csv", index=False)

    with open(a.inp / "RQ1_RQ2_summary.txt", "w", encoding="utf8") as f:
        pd.set_option("display.width", 220)
        pd.set_option("display.max_columns", 30)
        for k in sorted(P.k.unique()):
            for design in DESIGNS:
                x = P[(P.k == k) & (P.design == design)].sort_values("pooled", ascending=False)
                f.write(f"== RQ1 k={k} design={design}: pooled delta_tau vs {BASE} ({x.n_subjects.max()} subjects, random effects, HKSJ CI)\n")
                f.write(x[["metric", "pooled", "ci_lo", "ci_hi", "p", "p_holm", "n_pos", "n_subjects", "I2", "decision"]].round(3).to_string(index=False) + "\n\n")
        f.write("== RQ2 mixed-effects (tau, delta_tau ~ m + k100 + log10 LOC, random intercept per subject)\n")
        f.write(R.round(3).to_string(index=False) + "\n\n")
        f.write("== RQ2 mixed-effects, design / tier / number of MRs / k (tau, delta_tau ~ Cross + tier + m + k100, random intercept per subject)\n")
        f.write(RD.round(3).to_string(index=False) + "\n")
    print(f"[+] wrote {out} and {a.inp / 'RQ1_RQ2_summary.txt'}")


if __name__ == "__main__":
    main()
