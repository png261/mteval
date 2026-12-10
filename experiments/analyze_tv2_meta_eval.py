#!/usr/bin/env python3
"""
Analysis of run_tv2_meta_eval.py outputs: meta-metric behaviour and RQ1-RQ3 tables for TV2.

Run from code/:
    python experiments/analyze_tv2_meta_eval.py [--inp experiments/outputs/tv2_meta_eval]
Writes CSV tables next to the inputs (tables/*.csv) and prints a short summary.

Tables
  A_calibration.csv     per meta-metric: does it rank CTRL_oracle > CTRL_noise > CTRL_anti, and its neutral value
  B_health.csv          per meta-metric x condition: defined rate, distinct values across metrics, seed reliability,
                        agreement with Kendall tau
  B_failure.csv         per meta-metric: defined rate / reliability split by ground-truth saturation and MR scenario
  RQ1_tau.csv           tau, AUC, lift, share p<0.05 per subject x scenario size (m) x metric (k pooled)
  RQ2_factors.csv       mean tau per metric for k = 25 / 100, m = 1 / 2 / 3 / all, SIR / grep / LARGE
  RQ2_rank_stability.csv  Kendall W of the metric ranking across subjects, scenarios and k
  RQ3_mechanism.csv     per subject x MR: share of pairs whose arms run identical lines, MC per pair, MR kill share
  RQ3_mr_level.csv      MR-level checks: Ba et al. CV across MRs (Table 5 style) and Cao et al. MR-level correlation
  RQ3_cov.csv           tau vs tau | line coverage (partial Kendall) per metric
  W2_design.csv         week-2 report design per subject x metric (mean over k, seed): W = one tau over the pooled suites of
                        all single-MR cells; X = X:dirichlet; plus W_perMR (mean of per-MR taus) and X_uniform (X:all)
  W2_pooled_meta.csv    TV2 meta-metrics on the pooled Within suites, per subject x k x seed x metric
"""
import argparse
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

TV2 = ["MC_line", "MC_branch", "MC_func", "MC_perMR", "MC_pairmean", "C_diff", "C_diff_entropy", "C_pair", "C_sub",
       "BCMD", "BFHD", "BFMD", "SCMD", "SFHD", "SFMD", "ED_cosine", "ED_jaccard", "ED_weighted"]
DUP = {"C_diff", "BFHD", "BFMD"}  # exact duplicates of MC_line / BCMD: dropped from rankings
RANKED = [m for m in TV2 if m not in DUP]
META = ["kendall_tau", "concordance_ratio", "a12_median_split", "auc_roc", "top10_precision", "selection_regret",
        "fault_revelation_lift", "lift_per_mutant", "false_security_rate", "saturation_rate", "false_alarm_rate",
        "coeff_of_variation"]
LOWER_BETTER = {"selection_regret", "false_security_rate", "saturation_rate", "false_alarm_rate"}
# tiers of the catalog: small = the 7 SIR programs, medium = grep, large = SQLite, DuckDB (DBMS) and Z3 (SMT solver)
TIER = {**{s: "SIR" for s in ("tcas", "totinfo", "replace", "schedule", "schedule2", "print_tokens", "print_tokens2")},
        "grep": "grep", "sqlite": "LARGE", "duckdb": "LARGE", "z3": "LARGE"}


def kendall_w(mat):
    """Kendall's W for a (raters x items) matrix of scores (rank within each rater)."""
    mat = mat[~np.isnan(mat).any(axis=1)]
    m, n = mat.shape
    if m < 2 or n < 2:
        return np.nan
    r = np.apply_along_axis(stats.rankdata, 1, mat)
    s = ((r.sum(axis=0) - m * (n + 1) / 2) ** 2).sum()
    return 12 * s / (m ** 2 * (n ** 3 - n))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inp", type=Path, default=Path("experiments/outputs/tv2_meta_eval"))
    ap.add_argument("--no-mechanism", action="store_true", help="skip RQ3_mechanism (needs the subject packages)")
    args = ap.parse_args()
    out = args.inp / "tables"
    out.mkdir(exist_ok=True)
    d = pd.read_csv(args.inp / "meta.csv")
    d["tier"] = d.subject.map(TIER)
    d["cell"] = d.subject + "|" + d.scenario + "|" + d.k.astype(str) + "|" + d.seed.astype(str)
    real = d[d.metric.isin(TV2)].copy()

    # ---------------------------------------------------------------- A. calibration with the controls
    rows = []
    ctrl = d[d.metric.str.startswith("CTRL")].pivot_table(index="cell", columns="metric", values=META)
    for mm in META:
        sign = -1 if mm in LOWER_BETTER else 1
        o, n_, a = (ctrl[(mm, c)] if (mm, c) in ctrl.columns else pd.Series(np.nan, index=ctrl.index)
                    for c in ("CTRL_oracle", "CTRL_noise", "CTRL_anti"))
        both = o.notna() & n_.notna() & a.notna()
        rows.append({"meta_metric": mm,
                     "oracle_defined": o.notna().mean(), "noise_defined": n_.notna().mean(), "anti_defined": a.notna().mean(),
                     "oracle_mean": o.mean(), "noise_mean": n_.mean(), "anti_mean": a.mean(),
                     "oracle_beats_noise": float((sign * (o - n_) > 1e-12)[both].mean()) if both.any() else np.nan,
                     "noise_beats_anti": float((sign * (n_ - a) > 1e-12)[both].mean()) if both.any() else np.nan})
    A = pd.DataFrame(rows)
    A.to_csv(out / "A_calibration.csv", index=False)

    # ---------------------------------------------------------------- B. health of each meta-metric on real metrics
    def health(df):
        res = {}
        for mm in META:
            v = df[mm]
            per_cell = df.groupby("cell")[mm]
            distinct = per_cell.apply(lambda s: s.dropna().round(6).nunique()).mean()
            # agreement with tau across metrics inside a cell
            agree = []
            for _, g in df.groupby("cell"):
                g = g.dropna(subset=[mm, "kendall_tau"])
                if len(g) >= 5 and g[mm].std() > 0 and g.kendall_tau.std() > 0:
                    r = stats.spearmanr(g[mm], g.kendall_tau).statistic
                    agree.append(-r if mm in LOWER_BETTER else r)
            # reliability: same subject/scenario/k, seed 0 vs seed 1, correlation over metrics
            rel = []
            for _, g in df.groupby(["subject", "scenario", "k"]):
                w = g.pivot_table(index="metric", columns="seed", values=mm)
                if w.shape[1] == 2:
                    w = w.dropna()
                    if len(w) >= 5 and w.iloc[:, 0].std() > 0 and w.iloc[:, 1].std() > 0:
                        rel.append(stats.spearmanr(w.iloc[:, 0], w.iloc[:, 1]).statistic)
            res[mm] = {"defined": v.notna().mean(), "distinct_per_cell": distinct,
                       "agree_with_tau": np.mean(agree) if agree else np.nan,
                       "seed_reliability": np.mean(rel) if rel else np.nan, "n_cells": df.cell.nunique()}
        return res

    hrows = []
    for cond, df in [("all", real)] + [(f"tier={t}", g) for t, g in real.groupby("tier")] + \
                    [(f"m={m}", g) for m, g in real.groupby("m")] + [(f"k={k}", g) for k, g in real.groupby("k")]:
        for mm, h in health(df).items():
            hrows.append({"condition": cond, "meta_metric": mm, **h})
    B = pd.DataFrame(hrows)
    B.to_csv(out / "B_health.csv", index=False)

    # failure modes: ground-truth saturation bands and MR scenario
    real["gt_band"] = pd.cut(real.share_killed_by_every_suite, [-0.01, 0.1, 0.5, 1.01], labels=["<10%", "10-50%", ">50%"])
    frows = []
    for (band,), g in real.groupby(["gt_band"], observed=True):
        for mm, h in health(g).items():
            frows.append({"split": "gt_saturation", "value": str(band), "meta_metric": mm, **h})
    pd.DataFrame(frows).to_csv(out / "B_failure.csv", index=False)

    # ---------------------------------------------------------------- RQ1
    r1 = real.groupby(["subject", "m", "metric"]).agg(
        tau=("kendall_tau", "mean"), tau_sd=("kendall_tau", "std"), share_p05=("kendall_p", lambda p: float((p < 0.05).mean())),
        auc=("auc_roc", "mean"), lift=("lift_per_mutant", "mean"), tau_given_cov=("tau_given_cov", "mean"),
        cells=("cell", "nunique")).reset_index()
    r1.to_csv(out / "RQ1_tau.csv", index=False)

    # ---------------------------------------------------------------- RQ2
    f = []
    for name, col in [("k", "k"), ("m", "m"), ("tier", "tier"), ("subject", "subject")]:
        g = real.groupby([col, "metric"]).kendall_tau.mean().unstack(0)
        g.columns = [f"{name}={c}" for c in g.columns]
        f.append(g)
    R2 = pd.concat(f, axis=1).loc[RANKED]
    R2.to_csv(out / "RQ2_factors.csv")
    srows = []
    for name, col in [("across subjects", "subject"), ("across m", "m"), ("across k", "k"), ("across tier", "tier")]:
        mat = real[real.metric.isin(RANKED)].groupby([col, "metric"]).kendall_tau.mean().unstack("metric")[RANKED].to_numpy()
        srows.append({"factor": name, "kendall_W": kendall_w(mat), "n_conditions": mat.shape[0]})
    pd.DataFrame(srows).to_csv(out / "RQ2_rank_stability.csv", index=False)

    # ---------------------------------------------------------------- RQ3: coverage control
    cv = real.groupby(["tier", "metric"])[["kendall_tau", "tau_given_cov"]].mean().unstack(0)
    cv.to_csv(out / "RQ3_cov.csv")

    # ---------------------------------------------------------------- RQ3: MR-level (Ba CV across MRs, Cao MR-level)
    s = pd.read_csv(args.inp / "suites.csv.gz")
    w1 = s[s.scenario.str.startswith("M1:")].copy()
    w1["mr"] = w1.scenario.str[3:]
    mr_means = w1.groupby(["subject", "k", "seed", "mr", "metric"]).agg(score=("score", "mean"), gt=("gt", "mean")).reset_index()
    lv = []
    for (sid, k, seed, met), g in mr_means.groupby(["subject", "k", "seed", "metric"]):
        if met.startswith("CTRL") and met != "CTRL_oracle":
            continue
        sc, gt = g["score"].to_numpy(), g["gt"].to_numpy()
        cv_val = float(np.std(sc, ddof=1) / np.mean(sc)) if np.mean(sc) > 0 else np.nan
        rho = stats.spearmanr(sc, gt).statistic if len(g) >= 3 and np.std(sc) > 0 and np.std(gt) > 0 else np.nan
        lv.append({"subject": sid, "k": k, "seed": seed, "metric": met, "n_mrs": len(g), "cv_across_mrs": cv_val,
                   "gt_cv_across_mrs": float(np.std(gt, ddof=1) / np.mean(gt)) if np.mean(gt) > 0 else np.nan,
                   "mr_level_spearman": rho})
    L = pd.DataFrame(lv)
    L.to_csv(out / "RQ3_mr_level.csv", index=False)

    # ---------------------------------------------------------------- week-2 report design (agreed as the group's definition)
    from mteval.meta_metrics import META_METRICS, kendall_tau
    tv2_meta = {n: m for n, m in META_METRICS.items() if m.group in ("decision", "diagnostic", "dispersion")}
    pooled_rows = []
    single = s[s.scenario.str.startswith("M1:")]
    for (sid, k, seed, met), g in single.groupby(["subject", "k", "seed", "metric"]):
        sc, gt = g["score"].to_numpy(), g["gt"].to_numpy()
        ok = np.isfinite(sc)
        if ok.sum() < 5:
            continue
        row = {"subject": sid, "k": k, "seed": seed, "metric": met, "n_suites": int(ok.sum()), "n_mrs": g.scenario.nunique()}
        row["kendall_tau"], row["kendall_p"] = kendall_tau(sc[ok], gt[ok])
        for name, mm in tv2_meta.items():
            row[name] = float(mm.func(sc[ok], gt[ok], None))
        pooled_rows.append(row)
    P = pd.DataFrame(pooled_rows)
    P.to_csv(out / "W2_pooled_meta.csv", index=False)
    w2 = pd.DataFrame({
        "W_pooled": P.groupby(["subject", "metric"]).kendall_tau.mean(),
        "W_perMR": d[d.m == "1"].groupby(["subject", "metric"]).kendall_tau.mean(),
        "X_dirichlet": d[d.scenario == "X:dirichlet"].groupby(["subject", "metric"]).kendall_tau.mean(),
        "X_uniform": d[d.scenario == "X:all"].groupby(["subject", "metric"]).kendall_tau.mean(),
    })
    w2.to_csv(out / "W2_design.csv")

    # ---------------------------------------------------------------- RQ3: per-MR mechanism from the packages
    if not args.no_mechanism:
        warnings.filterwarnings("ignore")
        import json
        from mteval.core.subject import Subject
        mech = []
        for sid in sorted(d.subject.unique()):
            subj = Subject(sid)
            tel = subj.telemetry
            clean = json.loads((subj.path / "clean.json").read_text())
            mr = np.asarray(tel["mr_ids"]).astype(str)
            n = len(mr)
            valid = np.array([clean.get(str(i), {}).get("status", "pass") == "pass" for i in range(n)])
            xor_cnt = np.zeros(n)
            for i in range(0, n, 400):
                idx = np.arange(i, min(n, i + 400))
                a = np.asarray(tel["lines"][idx])
                xor_cnt[idx] = ((a[:, 0] > 0) != (a[:, 1] > 0)).sum(axis=1)
            kill = np.asarray(tel["kill_matrix"], bool)[np.asarray(tel["mutant_valid"], bool)]
            E = tel["lines"].shape[2]
            for m in sorted(set(mr)):
                p = np.flatnonzero((mr == m) & valid)
                mech.append({"subject": sid, "mr": m, "n_pairs": len(p),
                             "share_identical_arms": float(np.mean(xor_cnt[p] == 0)),
                             "mc_per_pair": float(np.mean(xor_cnt[p]) / E),
                             "share_pairs_killing_any": float(kill[:, p].any(axis=0).mean()),
                             "mutants_killed_by_mr": float(kill[:, p].any(axis=1).mean()),
                             "kills_on_identical_arm_pairs": float(kill[:, p[xor_cnt[p] == 0]].any(axis=0).mean())
                             if (xor_cnt[p] == 0).any() else np.nan})
        pd.DataFrame(mech).to_csv(out / "RQ3_mechanism.csv", index=False)

    # ---------------------------------------------------------------- summary print
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    print("A. calibration\n", A.round(3).to_string(index=False))
    print("\nB. health (all)\n", B[B.condition == "all"].round(3).to_string(index=False))
    print("\nRQ2 factors\n", R2.round(3).to_string())
    print("\nRQ2 rank stability\n", pd.read_csv(out / "RQ2_rank_stability.csv").round(3).to_string(index=False))


if __name__ == "__main__":
    main()
