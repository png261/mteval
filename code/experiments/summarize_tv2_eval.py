#!/usr/bin/env python3
"""
Text summary of a TV2 evaluation folder under the week-2 report design (the group's agreed definition):
  W = Within-MR: one Kendall tau over the pooled suites of all single-MR cells (tables/W2_pooled_meta.csv)
  X = Cross-MR: suites with Dirichlet(1, ..., 1) MR shares (scenario X:dirichlet in meta.csv)
Prints the numbers used in the report: tau per subject, Holm significance, tau by tier / k / metric group, ranking
stability, meta-metric health on both designs, seeded-fault tau, mechanism and coverage-control tables.

Run from code/ after analyze_tv2_meta_eval.py:
    python experiments/summarize_tv2_eval.py [experiments/outputs/tv2_eval_v2] > summary.txt
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

SIR = ("tcas", "totinfo", "replace", "schedule", "schedule2", "print_tokens", "print_tokens2")
TIER = {**{s: "SIR" for s in SIR}, "grep": "grep", "sqlite": "LARGE", "duckdb": "LARGE", "z3": "LARGE"}  # see analyze_tv2_meta_eval.py
R = ["MC_line", "MC_branch", "MC_func", "MC_perMR", "C_diff_entropy", "C_sub", "MC_pairmean", "BCMD", "SCMD", "SFHD", "SFMD",
     "BFHD", "BFMD", "ED_cosine", "ED_jaccard", "ED_weighted", "C_pair"]  # BFHD/BFMD differ from BCMD only with raw branch counts (packages >= 03/12)
GROUPS = {"MC (hợp)": ["MC_line", "MC_branch", "MC_func", "MC_perMR", "C_diff_entropy"],
          "khoảng cách theo cặp": ["MC_pairmean", "BCMD", "SCMD", "SFHD", "SFMD", "BFHD", "BFMD", "ED_cosine", "ED_jaccard", "ED_weighted"],
          "C_pair": ["C_pair"], "C_sub": ["C_sub"]}
GRP = {m: g for g, ms in GROUPS.items() for m in ms}
META = ["kendall_tau", "concordance_ratio", "a12_median_split", "auc_roc", "top10_precision", "selection_regret",
        "fault_revelation_lift", "lift_per_mutant", "false_security_rate", "saturation_rate", "false_alarm_rate",
        "coeff_of_variation"]
LOWER = {"selection_regret", "false_security_rate", "saturation_rate", "false_alarm_rate"}


def holm(df):
    df = df.copy()
    df["p_holm"] = df.groupby(["subject", "k", "seed"]).kendall_p.transform(lambda p: multipletests(p.fillna(1), method="holm")[1])
    df["sig"] = (df.p_holm < 0.05) & (df.kendall_tau > 0)
    return df


def kendall_w(mat):
    mat = mat[~np.isnan(mat).any(axis=1)]
    m, n = mat.shape
    if m < 2:
        return np.nan
    r = np.apply_along_axis(stats.rankdata, 1, mat)
    return 12 * ((r.sum(axis=0) - m * (n + 1) / 2) ** 2).sum() / (m ** 2 * (n ** 3 - n))


def health(df, cell_cols):
    df = df.copy()
    df["cell"] = df[cell_cols].astype(str).agg("|".join, axis=1)
    ctrl = df[df.metric.str.startswith("CTRL")]
    real = df[df.metric.isin(R)]
    rows = []
    for mm in [c for c in META if c in df]:
        sign = -1 if mm in LOWER else 1
        pv = ctrl.pivot_table(index="cell", columns="metric", values=mm)
        o, n_, a = (pv[c] if c in pv else pd.Series(np.nan, index=pv.index) for c in ("CTRL_oracle", "CTRL_noise", "CTRL_anti"))
        both = o.notna() & n_.notna() & a.notna()
        agree, rel = [], []
        for _, g in real.groupby("cell"):
            g = g.dropna(subset=[mm, "kendall_tau"])
            if len(g) >= 5 and g[mm].std() > 0 and g.kendall_tau.std() > 0:
                agree.append(sign * stats.spearmanr(g[mm], g.kendall_tau).statistic)
        for _, g in real.groupby([c for c in cell_cols if c != "seed"]):
            w = g.pivot_table(index="metric", columns="seed", values=mm).dropna()
            if w.shape[1] == 2 and len(w) >= 5 and w.iloc[:, 0].std() > 0 and w.iloc[:, 1].std() > 0:
                rel.append(stats.spearmanr(w.iloc[:, 0], w.iloc[:, 1]).statistic)
        rows.append({"meta": mm, "defined": real[mm].notna().mean(),
                     "oracle>noise": float((sign * (o - n_) > 1e-12)[both].mean()) if both.any() else np.nan,
                     "noise>anti": float((sign * (n_ - a) > 1e-12)[both].mean()) if both.any() else np.nan,
                     "oracle": o.mean(), "noise": n_.mean(), "anti": a.mean(),
                     "distinct": real.groupby("cell")[mm].apply(lambda s: s.dropna().round(6).nunique()).mean(),
                     "agree_tau": np.mean(agree) if agree else np.nan, "seed_rel": np.mean(rel) if rel else np.nan})
    return pd.DataFrame(rows)


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else "experiments/outputs/tv2_eval_v2")
    T = B / "tables"
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    pd.set_option("display.max_rows", 400)
    d = pd.read_csv(B / "meta.csv")
    P = pd.read_csv(T / "W2_pooled_meta.csv")
    info = json.loads((B / "run_info.json").read_text())
    print("== dataset", info.get("dataset"), "| params", {k: v for k, v in info["params"].items() if k != "subjects"})
    print("== subjects", {s: {"md5": v["manifest_md5"][:8], "gt": v.get("gt"), "gt_mutants": v.get("n_gt_mutants"),
                              "valid_pairs": v["n_valid_pairs"], "mrs": len(v["mrs"])} for s, v in info["subjects"].items()})
    sub = [s for s in list(SIR) + ["grep", "sqlite", "duckdb", "z3"] if s in set(d.subject)]

    # ground truth per subject (Dirichlet cross and single MR)
    g = d[d.metric == "MC_line"].assign(typ=lambda x: np.where(x.scenario == "X:dirichlet", "X", np.where(x.m == "1", "W", "other")))
    print("== ground truth (mean over cells)")
    print(g[g.typ != "other"].groupby(["subject", "typ"])[["gt_mean", "gt_std", "gt_distinct", "share_killed_by_every_suite"]]
          .mean().unstack("typ").reindex(sub).round(3).to_string())

    W = holm(P[P.metric.isin(R)])
    X = holm(d[(d.scenario == "X:dirichlet") & d.metric.isin(R)])
    for name, df in [("W", W), ("X", X)]:
        print(f"\n== {name}: τ per metric x subject (mean k, seed)")
        t = df.groupby(["metric", "subject"]).kendall_tau.mean().unstack()[sub].loc[R]
        t["TB"] = t.mean(axis=1)
        print(t.round(2).to_string())
        print(f"== {name}: share of cells significant after Holm (τ > 0)")
        print(df.groupby(["metric", "subject"]).sig.mean().unstack()[sub].loc[R].round(2).to_string())
        print(f"== {name}: share sig by subject (all metrics)", df.groupby("subject").sig.mean().reindex(sub).round(2).to_dict())
        df = df.assign(tier=df.subject.map(TIER), group=df.metric.map(GRP))
        print(f"== {name}: τ by tier x group")
        print(df.groupby(["tier", "group"]).kendall_tau.mean().unstack().round(3).to_string())
        print(f"== {name}: τ by tier x k x group")
        print(df.groupby(["tier", "k", "group"]).kendall_tau.mean().unstack().round(3).to_string())
        b = df.groupby(["subject", "metric"]).kendall_tau.mean().reset_index()
        print(f"== {name}: best metric per subject")
        print(b.loc[b.groupby("subject").kendall_tau.idxmax()].set_index("subject").reindex(sub).round(3).to_string())
        a = df.groupby(["subject", "metric"]).kendall_tau.mean().unstack()[R].to_numpy()
        kk = df.groupby(["k", "metric"]).kendall_tau.mean().unstack()[R].to_numpy()
        tt = df.groupby(["tier", "metric"]).kendall_tau.mean().unstack()[R].to_numpy()
        print(f"== {name}: Kendall W across subjects {kendall_w(a):.2f} | across k {kendall_w(kk):.2f} | across tier {kendall_w(tt):.2f}")
    wx = pd.DataFrame({"W": W.groupby("metric").kendall_tau.mean(), "X": X.groupby("metric").kendall_tau.mean()}).loc[R]
    print("\n== agreement of the W and X rankings (Spearman over metrics):", round(stats.spearmanr(wx.W, wx.X).statistic, 2))
    w2 = pd.read_csv(T / "W2_design.csv")
    print("== W pooled vs W per-MR average (sensitivity), MC_line / BCMD / C_pair")
    print(w2[w2.metric.isin(["MC_line", "BCMD", "C_pair"])].set_index(["metric", "subject"])[["W_pooled", "W_perMR", "X_dirichlet", "X_uniform"]]
          .round(2).to_string())

    print("\n== meta-metric health, W (pooled)")
    print(health(P, ["subject", "k", "seed"]).round(2).to_string(index=False))
    print("== meta-metric health, X (Dirichlet)")
    print(health(d[d.scenario == "X:dirichlet"], ["subject", "k", "seed"]).round(2).to_string(index=False))
    sat = d[(d.scenario == "X:dirichlet") & d.metric.isin(R)].copy()
    sat["band"] = pd.cut(sat.share_killed_by_every_suite, [-0.01, 0.1, 0.5, 1.01], labels=["<10%", "10-50%", ">50%"])
    print("== X: τ seed reliability by ground-truth saturation band")
    for band, gg in sat.groupby("band", observed=True):
        rel = []
        for _, h in gg.groupby(["subject", "k"]):
            w = h.pivot_table(index="metric", columns="seed", values="kendall_tau").dropna()
            if w.shape[1] == 2 and len(w) >= 5 and w.iloc[:, 0].std() > 0 and w.iloc[:, 1].std() > 0:
                rel.append(stats.spearmanr(w.iloc[:, 0], w.iloc[:, 1]).statistic)
        print(f"   {band}: reliability {np.mean(rel) if rel else np.nan:.2f} over {len(rel)} subject x k, subjects {sorted(set(gg.subject))}")

    sf_path = B / "seeded_meta.csv"
    if sf_path.exists():
        s = pd.read_csv(sf_path)
        print("\n== seeded faults: τ(MS_mt, SF) on X", s[s.scenario == "X:dirichlet"].groupby("subject").tau_ms_vs_sf.mean().round(2).to_dict())
        print("== seeded faults: SF mean / distinct on X", s[s.scenario == "X:dirichlet"].groupby("subject")[["sf_mean", "sf_distinct"]].mean().round(2).to_dict())
        print("== seeded faults: τ(metric, SF) on X")
        print(s[(s.scenario == "X:dirichlet") & s.metric.isin(R)].groupby(["metric", "subject"]).kendall_tau.mean().unstack().loc[R].round(2).to_string())

    print("\n== RQ3 mechanism")
    print(pd.read_csv(T / "RQ3_mechanism.csv").round(4).to_string(index=False))
    m = pd.read_csv(T / "RQ3_mechanism.csv")
    print("== mechanism by subject (mean over MRs)")
    print(m.groupby("subject")[["share_identical_arms", "mc_per_pair", "kills_on_identical_arm_pairs", "mutants_killed_by_mr"]].mean().reindex(sub).round(3).to_string())
    print("== RQ3 τ vs τ|cov (all scenarios)")
    print(pd.read_csv(T / "RQ3_cov.csv", header=[0, 1], index_col=0).round(3).to_string())
    L = pd.read_csv(T / "RQ3_mr_level.csv")
    M = ["MC_line", "C_sub", "BCMD", "SFMD", "C_pair", "CTRL_oracle"]
    print("== CV across MRs (Ba Table 5 style)")
    print(L[L.metric.isin(M)].groupby(["metric", "subject"]).cv_across_mrs.mean().unstack()[sub].round(2).to_string())
    print("== MR-level Spearman (Cao style; 3 MRs SIR and Z3, 6 grep and DBMS)")
    print(L[L.metric.isin(M)].groupby(["metric", "subject"]).mr_level_spearman.mean().unstack()[sub].round(2).to_string())
    x = pd.read_csv(T / "W2_design.csv").set_index(["subject", "metric"]).join(
        L[L.metric.isin(R)].groupby(["subject", "metric"]).mr_level_spearman.mean().rename("mr_level")).dropna()
    print(f"== what pooled W measures ({len(x)} subject x metric): Spearman with MR-level rho "
          f"{stats.spearmanr(x.W_pooled, x.mr_level).statistic:.2f}, with per-MR tau {stats.spearmanr(x.W_pooled, x.W_perMR).statistic:.2f}, "
          f"with X {stats.spearmanr(x.W_pooled, x.X_dirichlet).statistic:.2f}")
    cst = d[d.metric.isin(R)].assign(const=lambda x: x.score_distinct <= 1)
    print("== share of cells with constant score", cst.groupby("subject").const.mean().reindex(sub).round(2).to_dict())


if __name__ == "__main__":
    main()
