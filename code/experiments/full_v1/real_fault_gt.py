"""Second ground truth from the existing seeded / real faults (no rerun; reads results/scores/).

For every subject whose suites have a fault-detection matrix (*.faults.npz, key 'detect', suites x faults):
  FDR(T) = share of the faults detected by at least one suite of this configuration that suite T detects
           (same idea as M* for mutants).
Then, at the Table IV configuration (k = 100, m = Ms, 3 seeds pooled), for each Table IV metric:
  tau_fault = Kendall tau_b(metric, FDR)      tau_ms = tau_b(metric, MS_mt_rel_strict) on the same suites
  delta_fault = tau_fault(metric) - tau_fault(C_line), paired bootstrap CI, Holm within subject.
Also reports how informative the faults are (how many are detected by some but not all suites, the tau cap)
and whether MS and FDR agree on the order of suites.

Outputs: results/meta/real_fault_gt.csv, real_fault_pooled.csv, real_fault_report.md

  cd code/experiments/full_v1
  ../../.venv/bin/python real_fault_gt.py            # k = 100
  ../../.venv/bin/python real_fault_gt.py --k 25
"""
from __future__ import annotations

import argparse
import warnings

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import common as C
from meta_eval import TABLE4_METRICS, defined, finite, load_subject, tau
from mteval.inference import dersimonian_laird_meta_analysis, holm_adjusted_pvalues
from mteval.meta_metrics import paired_delta_tau
from mteval.meta_metrics.extras.max_attainable_tau import max_attainable_tau


def analyse(name: str, k: int):
    df, det, cols = load_subject(name)
    if df is None or det is None or det.ndim != 2 or det.shape[1] == 0:
        return None, None
    ms = int(df["m"].max())
    sel = ((df["k"] == k) & (df["m"] == ms)).to_numpy()
    t, D = df[sel].reset_index(drop=True), det[sel].astype(bool)
    hit = D.any(axis=0)
    info = {"subject": name, "n_suites": len(t), "n_faults": D.shape[1], "n_detected_by_some": int(hit.sum()),
            "n_informative": int((hit & ~D.all(axis=0)).sum())}
    if not hit.any():
        info.update(fdr_constant=True)
        return info, []
    t["FDR"] = D[:, hit].mean(axis=1)
    fdr = t["FDR"].to_numpy(float)
    info.update(fdr_constant=not defined(fdr), fdr_distinct=len(np.unique(np.round(fdr, 12))),
                tau_cap=max_attainable_tau(fdr),
                tau_ms_vs_fdr=tau(*finite(t, [C.MAIN_GT, "FDR"])[[C.MAIN_GT, "FDR"]].to_numpy(float).T))
    if info["fdr_constant"]:
        return info, []
    rows = []
    for met in [m for m in TABLE4_METRICS if m in t.columns]:
        g = finite(t, [met, "FDR", C.MAIN_GT, C.BASELINE])
        x, f, y, z = (g[c].to_numpy(float) for c in (met, "FDR", C.MAIN_GT, C.BASELINE))
        r = {"subject": name, "metric": met, "n": len(g), "tau_fault": tau(x, f), "tau_ms": tau(x, y),
             "delta_fault": np.nan, "ci_lo": np.nan, "ci_hi": np.nan, "p": np.nan}
        if met != C.BASELINE and defined(x, f) and defined(z):
            d, (lo, hi), p = paired_delta_tau(x, z, f, n_boot=C.N_BOOT, seed=2026)
            r.update(delta_fault=d, ci_lo=lo, ci_hi=hi, p=p)
        rows.append(r)
    return info, rows


def pool(df: pd.DataFrame, col: str) -> pd.DataFrame:
    out = []
    for met, g in df.groupby("metric"):
        g = g[np.isfinite(g[col])]
        r = {"metric": met, "n_subjects": len(g), f"{col}_median": g[col].median() if len(g) else np.nan}
        if len(g) >= 2:
            res = dersimonian_laird_meta_analysis(g[col].tolist(), g["n"].tolist())
            r.update({f"{col}_pooled": res["pooled_rho"], f"{col}_ci_lo": res["ci_95"][0],
                      f"{col}_ci_hi": res["ci_95"][1], f"{col}_i2": res["i_squared"]})
        out.append(r)
    return pd.DataFrame(out)


def md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    s = "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
    for _, r in df.iterrows():
        s += "| " + " | ".join(f"{v:.2f}" if isinstance(v, (float, np.floating)) and np.isfinite(v)
                               else ("–" if isinstance(v, (float, np.floating)) else str(v)) for v in r) + " |\n"
    return s


def main():
    warnings.filterwarnings("ignore")
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=C.MAIN_K)
    a = ap.parse_args()

    infos, rows = [], []
    for name in C.SUBJECTS:
        info, r = analyse(name, a.k)
        if info is None:
            print(f"[skip] {name}: no fault-detection matrix")
            continue
        infos.append(info)
        if r:
            kr = pd.DataFrame(r)
            kr["p_holm"] = holm_adjusted_pvalues(kr["p"].to_numpy(float))
            rows.append(kr)
        print(f"[done] {name}: {info['n_informative']} informative of {info['n_faults']} faults", flush=True)

    out_dir = C.OUT_DIR / "meta"
    out_dir.mkdir(parents=True, exist_ok=True)
    inf = pd.DataFrame(infos)
    rep = [f"# Real / seeded faults as a second ground truth (k = {a.k}, m = Ms, 3 seeds)\n",
           "## How informative are the faults?\n",
           "n_informative = faults detected by some but not all suites; tau_cap = largest tau_b any metric "
           "could reach against FDR; tau_ms_vs_fdr = do MS and FDR order suites the same way?\n", md(inf)]
    if rows:
        res = pd.concat(rows, ignore_index=True)
        res.to_csv(out_dir / f"real_fault_gt_k{a.k}.csv", index=False)
        pf, pm = pool(res, "tau_fault"), pool(res, "tau_ms")
        both = pf.merge(pm[["metric", "tau_ms_median"] + [c for c in pm.columns if c == "tau_ms_pooled"]],
                        on="metric", how="left").sort_values("tau_fault_median", ascending=False)
        both.to_csv(out_dir / f"real_fault_pooled_k{a.k}.csv", index=False)
        rep += ["\n## tau_b against faults vs against mutants (same subjects, same suites)\n", md(both)]
        ok = both["tau_fault_median"].notna() & both["tau_ms_median"].notna()
        if ok.sum() >= 4:
            rho = spearmanr(both.loc[ok, "tau_fault_median"], both.loc[ok, "tau_ms_median"]).statistic
            rep.append(f"\nSpearman between the ranking of metrics by faults and by mutants: {rho:.2f} "
                       f"({int(ok.sum())} metrics)\n")
        sig = res[(res["p_holm"] < 0.05) & (res["delta_fault"] > 0)]
        rep.append(f"\nDelta-tau vs {C.BASELINE} against faults significant after Holm: {len(sig)} of "
                   f"{int(res['p'].notna().sum())} tests"
                   + ("" if sig.empty else ": " + ", ".join(f"{r.metric}@{r.subject}" for r in sig.itertuples())) + "\n")
        mc = res[res["metric"] == "MC_line"].set_index("subject")[["tau_fault", "tau_ms", "delta_fault", "ci_lo", "ci_hi"]]
        rep += ["\n## MC_line per subject\n", md(mc.reset_index())]
    inf.to_csv(out_dir / f"real_fault_info_k{a.k}.csv", index=False)
    (out_dir / f"real_fault_report_k{a.k}.md").write_text("\n".join(rep), encoding="utf-8")
    print("\n".join(rep))


if __name__ == "__main__":
    main()