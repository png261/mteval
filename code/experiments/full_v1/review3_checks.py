"""Numbers asked for by the review of the third submission (23/12/2026). Reads committed result files only.

  branch_tau    mean tau_b of C_branch with MS at k = 100, m = M_s, t CI over the 11 systems (results/meta/table4_rq1.csv)
  rq2_holm      Holm over the 19 changes of tau_b of RQ2 (results/meta_v3/rq2_factors.csv); p from the t CI of each row
  sir_one_unit  RQ1 with the seven SIR programs averaged into one unit: 5 units for MC and BCMD, 2 for k-MR, 1 for TSDm
  cross_check   MC_line against C_line in the cross-check (tv2_v5, Cross-MR, k = 100): Holm under several family sizes
  ms_spread     spread of the mutation score over the 300 suites of each system (results/scores_main_k100.csv.gz): does MS pile up
                at 0 or 1 at fixed size, the concern of Chen et al. (ASE 2020)? mean = median, lo/hi = min/max

Writes results/meta_v3/review3_checks.csv.

  python review3_checks.py
"""
from __future__ import annotations

import math

import pandas as pd
from scipy import stats

import common as C
from paper_v3 import BASE, META, OUT, PRIMARY, TV2, deltas, holm, load_tau, pool

SIR = ["tcas", "totinfo", "replace", "schedule", "schedule2", "print_tokens", "print_tokens2"]
K = 100


def branch_tau(t4: pd.DataFrame) -> list[dict]:
    tau = t4[(t4["k"] == K) & (t4["metric"] == BASE)].set_index("subject")["tau"]
    return [{"check": "branch_tau", "metric": BASE, **pool(tau), "note": f"k={K}, m=M_s; min {tau.min():.3f}, max {tau.max():.3f}"}]


def rq2_holm() -> list[dict]:
    f = pd.read_csv(OUT / "rq2_factors.csv").dropna(subset=["mean"])
    se = (f["hi"] - f["lo"]) / (2 * stats.t.ppf(0.975, f["n"] - 1))
    f["p"] = 2 * stats.t.sf((f["mean"] / se).abs(), f["n"] - 1)
    f["p_holm"] = holm(f["p"].tolist())
    return [{"check": "rq2_holm", "metric": f"{r.factor}:{r.metric}", "n": int(r.n), "mean": r["mean"], "lo": r.lo, "hi": r.hi,
             "p": r.p, "p_holm": r.p_holm, "note": f"Holm over {len(f)} changes"} for _, r in f.iterrows()]


def sir_one_unit(t4: pd.DataFrame) -> list[dict]:
    rows = []
    for m in PRIMARY:
        d = deltas(t4, m, BASE, K)
        sir = d[d.index.isin(SIR)]
        if sir.empty:
            continue
        units = pd.concat([pd.Series({"SIR": sir.mean()}), d[~d.index.isin(SIR)]])
        rows.append({"check": "sir_one_unit", "metric": m, **pool(units),
                     "note": f"SIR = mean of {len(sir)} programs ({sir.mean():+.3f}); units: " + ";".join(f"{s}={v:+.3f}" for s, v in units.items())})
    return rows


def cross_check() -> list[dict]:
    d = pd.read_csv(TV2 / "RQ1_delta_pooled.csv").query("k == @K and design == 'X'").set_index("metric")
    r = d.loc["MC_line"]
    published = ["MC_line", "MC_branch", "MC_func", "SCMD", "BCMD", "SFMD", "BFMD", "SFHD", "BFHD"]  # report, Table 6.x (tab:tv2-delta)
    rows = [{"check": "cross_check", "metric": "MC_line", "n": int(r.n_subjects), "mean": r.pooled, "lo": r.ci_lo, "hi": r.ci_hi, "p": r.p,
             "p_holm": r.p_holm, "note": f"Holm over the {len(d)} measures of the cross-check (as committed)"}]
    for name, fam in (("the 9 published measures of the cross-check table", published), ("MC_line and BCMD, the two main measures scored there", ["MC_line", "BCMD"])):
        ph = holm(d.loc[fam, "p"].tolist())[fam.index("MC_line")]
        rows.append({**rows[0], "p_holm": ph, "note": f"Holm over {name}"})
    rows.append({**rows[0], "p_holm": min(1.0, 4 * r.p), "note": "4 x p: a family of four, the size of the main analysis (k-MR and TSDm are not scored in the cross-check)"})
    return rows


def ms_spread() -> list[dict]:
    rows = []
    for s, x in pd.read_csv(C.MAIN_SCORES).groupby("subject", sort=False)[C.MAIN_GT]:
        rows.append({"check": "ms_spread", "metric": s, "n": len(x), "mean": x.median(), "lo": x.min(), "hi": x.max(), "sd": x.std(ddof=1),
                     "note": f"{x.nunique()} distinct values; most frequent value in {x.value_counts(normalize=True).iloc[0]:.0%} of suites; "
                             f"{(x < 0.1).mean():.0%} of suites below 0.1, {(x > 0.9).mean():.0%} above 0.9"})
    return rows


def main() -> None:
    t4 = load_tau(META / "extra_tau.csv")
    df = pd.DataFrame(branch_tau(t4) + rq2_holm() + sir_one_unit(t4) + cross_check() + ms_spread())
    cols = ["check", "metric", "n", "mean", "lo", "hi", "p", "p_holm", "sd", "pos", "note"]
    df[cols].to_csv(OUT / "review3_checks.csv", index=False, float_format="%.6g")
    with pd.option_context("display.width", 250, "display.max_colwidth", 90, "display.max_rows", 99):
        print(df[cols[:8] + ["note"]].round(4).to_string(index=False))
    assert not math.isnan(df["mean"].iloc[0])


if __name__ == "__main__":
    main()
