"""Pool the extra meta-metrics of full_v1 over subjects (no rerun; reads results/meta/*.csv).

Outputs (results/meta/):
  pooled_registered.csv   metric x meta-metric: median, q1, q3 over subjects, n_subjects defined
  rank_agreement.csv      per meta-metric: Spearman between its ranking of metrics and the Kendall ranking
  pooled_binary.csv       per metric x method: median over subjects of the per-fault mean correlation
  pooled_size.csv         per metric: median over subjects of the size-control measures
  pooled_meta_report.md   the same tables in Markdown

  python pool_meta.py [results/meta]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

META = Path(sys.argv[1] if len(sys.argv) > 1 else "results/meta")

# rows of Table IV of the paper (paper/content/*/tables/table4-rq1.tex), as named in full_v1/meta_eval.py
TABLE4 = ["C_random", "C_line", "C_branch", "MC_line", "MC_branch", "MC_func", "BCMD", "SCMD", "C_hit_diff",
          "BFHD", "SFHD", "A_kMR1_branch", "A_kMR3_branch", "TD_levenshtein", "TD_lexical", "TD_tfidf", "TSDm"]
# MTcov_suite is left out: its definition (Liu 2024, paywalled) could not be checked against the paper
LOWER_IS_BETTER = {"selection_regret", "false_security_rate", "saturation_rate", "false_alarm_rate"}
NOT_DIRECTIONAL = {"coeff_of_variation"}          # dispersion, says nothing about fault detection
# computed in registered_meta.csv with MS as the outcome: "detected" = MS > 0 holds for every suite,
# so these are degenerate there; the per-fault versions are in binary_outcome.csv
DEGENERATE_HERE = {"point_biserial", "rank_biserial", "fault_revelation_lift"}


def summarise(df, cols, by="metric"):
    rows = []
    for met, g in df.groupby(by):
        r = {by: met}
        for c in cols:
            v = g[c].to_numpy(float)
            v = v[np.isfinite(v)]
            r[f"{c}_median"] = np.median(v) if len(v) else np.nan
            r[f"{c}_q1"] = np.percentile(v, 25) if len(v) else np.nan
            r[f"{c}_q3"] = np.percentile(v, 75) if len(v) else np.nan
            r[f"{c}_n"] = len(v)
        rows.append(r)
    return pd.DataFrame(rows)


def keep_table4(df):
    df = df[df["metric"].isin(TABLE4)].copy()
    if "duplicate_of" in df:
        df = df[df["duplicate_of"].fillna("").eq("")]
    return df


def md_table(df, cols, fmt="{:.2f}"):
    head = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
    body = ""
    for _, r in df.iterrows():
        body += "| " + " | ".join(fmt.format(r[c]) if isinstance(r[c], (float, np.floating)) and np.isfinite(r[c])
                                    else ("–" if isinstance(r[c], (float, np.floating)) else str(r[c])) for c in cols) + " |\n"
    return head + body


def main():
    out = []
    # ---------------------------------------------------------------- registered meta-metrics
    reg = keep_table4(pd.read_csv(META / "registered_meta.csv"))
    mm = [c for c in reg.columns if c not in ("subject", "metric", "duplicate_of")]
    pooled = summarise(reg, mm)
    pooled.to_csv(META / "pooled_registered.csv", index=False)

    usable = [c for c in mm if c not in DEGENERATE_HERE]
    show = pooled[["metric"] + [f"{c}_median" for c in usable]].rename(
        columns={f"{c}_median": c for c in usable}).sort_values("kendall_tau", ascending=False)
    out.append("## Registered meta-metrics (median over subjects, k = 100, all MRs)\n")
    out.append(f"Left out as degenerate in this file: {', '.join(sorted(DEGENERATE_HERE))} "
               "(outcome = MS > 0 is true for every suite; see the per-fault table below).\n")
    out.append(md_table(show, ["metric"] + usable))

    # does the ranking of metrics change with the meta-metric?
    base = show.set_index("metric")["kendall_tau"]
    agree = []
    for c in usable:
        if c == "kendall_tau" or c in NOT_DIRECTIONAL:
            continue
        s = show.set_index("metric")[c]
        ok = base.notna() & s.notna()
        if ok.sum() < 4:
            agree.append({"meta_metric": c, "n_metrics": int(ok.sum()), "spearman_with_kendall_ranking": np.nan})
            continue
        sign = -1 if c in LOWER_IS_BETTER else 1
        rho = spearmanr(base[ok], sign * s[ok]).statistic
        agree.append({"meta_metric": c, "n_metrics": int(ok.sum()), "spearman_with_kendall_ranking": rho,
                      "top_metric": (s[ok].idxmin() if sign < 0 else s[ok].idxmax())})
    agree = pd.DataFrame(agree)
    agree.to_csv(META / "rank_agreement.csv", index=False)
    out.append("\n## Does the ranking of metrics depend on the meta-metric?\n")
    out.append("Spearman between the ranking of Table IV metrics by each meta-metric and by Kendall τb "
               "(lower-is-better meta-metrics flipped). Near 1 = same ranking.\n")
    out.append(md_table(agree, list(agree.columns)))

    # ---------------------------------------------------------------- per-fault binary outcome
    b = META / "binary_outcome.csv"
    if b.exists():
        bo = keep_table4(pd.read_csv(b))
        rows = []
        for (met, method), g in bo.groupby(["metric", "method"]):
            v = g["mean"].to_numpy(float)
            v = v[np.isfinite(v)]
            rows.append({"metric": met, "method": method, "median_over_subjects": np.median(v) if len(v) else np.nan,
                         "n_subjects": len(v), "subjects": ",".join(sorted(g["subject"]))})
        pb = pd.DataFrame(rows).sort_values(["method", "median_over_subjects"], ascending=[True, False])
        pb.to_csv(META / "pooled_binary.csv", index=False)
        out.append("\n## Per-fault binary outcome (seeded / real faults)\n")
        out.append("Per subject: mean over faults of the correlation between metric score and "
                   "'suite detects this fault'; here the median over subjects.\n")
        out.append(md_table(pb, ["metric", "method", "median_over_subjects", "n_subjects"]))

    # ---------------------------------------------------------------- size control
    s = META / "size_control.csv"
    if s.exists():
        sc = keep_table4(pd.read_csv(s))
        cols = ["tau_raw", "partial_tau_size", "fixed_size_tau", "incremental_r2"]
        ps = summarise(sc, cols)
        ps.to_csv(META / "pooled_size.csv", index=False)
        show = ps[["metric"] + [f"{c}_median" for c in cols]].rename(
            columns={f"{c}_median": c for c in cols}).sort_values("tau_raw", ascending=False)
        out.append("\n## Size control (k = 25/50/100 pooled, median over subjects)\n")
        out.append("tau_raw mixes suite size; partial_tau_size and fixed_size_tau remove it.\n")
        out.append(md_table(show, ["metric"] + cols))

    (META / "pooled_meta_report.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))
    print(f"\nwritten: {META}/pooled_registered.csv, rank_agreement.csv, pooled_binary.csv, "
          f"pooled_size.csv, pooled_meta_report.md")


if __name__ == "__main__":
    main()