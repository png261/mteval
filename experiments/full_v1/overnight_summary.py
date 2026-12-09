"""Overnight step 5: one Markdown summary of the overnight run + a bundle for download.

Writes results_combo/OVERNIGHT_SUMMARY.md and results_combo_bundle_<time>.tar.gz (meta/, cost/, logs/,
summary, provenance; not the score chunks).
"""

from __future__ import annotations

import glob
import json
import os
import tarfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

import common as C

KEY = ["C_random", "C_line", "C_branch", "MC_line", "MC_branch", "SCMD", "C_hit_diff", "BFHD", "SFHD",
       "MTcov_suite", "TD_levenshtein", "TSDm"]


def md(df: pd.DataFrame, fmt=".3f") -> str:
    if df is None or df.empty:
        return "_(none)_\n"
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join("—" if isinstance(v, float) and not np.isfinite(v)
                                     else (format(v, fmt) if isinstance(v, float) else str(v)) for v in r) + " |")
    return "\n".join(out) + "\n"


def read(p):
    return pd.read_csv(p) if Path(p).exists() else None


def main():
    out = C.OUT_DIR
    meta = out / C.META_NAME
    L = [f"# Overnight run — Figure 2 by MR combination, significance over m, metric cost",
         f"", f"Written {time.strftime('%Y-%m-%d %H:%M:%S %z')}. Data: `{C.DATA_DIR}`.", ""]
    prov = out / "provenance.txt"
    if prov.exists():
        L += ["## Provenance", "```", prov.read_text().strip(), "```", ""]
    sm = out / "suites" / "_summary.json"
    if sm.exists():
        s = json.load(open(sm))
        L += ["## Suites", f"k = {s['k']}, {s['n_per_combo']} suites per MR combination per seed, seeds {s['seeds']} "
              f"(m < Ms; m = Ms reused from the main run).", "",
              md(pd.DataFrame([{"subject": k, "suites": v} for k, v in s["suites"].items()])), ""]

    # 1. cost
    cost = [pd.read_csv(p) for p in sorted(glob.glob(str(out / "cost" / "*.csv"))) if Path(p).stem in C.SUBJECTS]
    if cost:
        c = pd.concat(cost, ignore_index=True)
        L += ["## 1. Cost per metric (k = 100, m = Ms, 20 suites per subject)", "",
              "Mean over subjects; `max` = the slowest / most memory-hungry subject.", ""]
        agg = c.groupby("metric").agg(warm_ms=("warm_ms", "mean"), warm_ms_max=("warm_ms", "max"),
                                      cold_s=("cold_s", "mean"), cold_s_max=("cold_s", "max"),
                                      peak_mb=("peak_mb", "mean"), peak_mb_max=("peak_mb", "max"),
                                      errors=("error", lambda e: int((e.fillna("") != "").sum())))
        L += [md(agg.sort_values("warm_ms", ascending=False).reset_index(), ".2f"), ""]
        js = [json.load(open(p)) for p in sorted(glob.glob(str(out / "cost" / "*.json"))) if Path(p).stem in C.SUBJECTS]
        L += ["Subject load:", "", md(pd.DataFrame(js)[["subject", "load_s", "max_rss_mb"]], ".1f"), ""]

    # 2. Figure 2 by combination
    for source in ("combo", "main"):
        s = read(meta / f"fig2_combo_summary_{source}.csv")
        if s is None:
            continue
        L += [f"## 2. Figure 2 data — source `{source}`", "",
              "Median τ_b over MR combinations, mean over subjects with the same Ms "
              "(per-subject values and IQR: `meta/fig2_combo_summary_*.csv`).", ""]
        s = s[s["metric"].isin(KEY)]
        for ms, g in s.groupby("Ms"):
            t = g.groupby(["metric", "m"])["median"].mean().unstack("m")
            t = t.reindex([m for m in KEY if m in t.index])
            t.columns = [f"m={c}" for c in t.columns]
            L += [f"**Ms = {ms}** ({g['subject'].nunique()} subjects; mean suites per combination: "
                  f"{g.loc[g['m'] < g['Ms'], 'suites_per_combo'].mean():.0f} at m < Ms)", "", md(t.reset_index()), ""]
        d = read(meta / f"fig2_delta_{source}.csv")
        if d is not None:
            sig = d[(d["p_holm"] < 0.05)].sort_values(["subject", "m", "delta_tau"], ascending=[True, True, False])
            L += [f"Δτ vs C_line significant after Holm (within subject, over all m × metric), source `{source}`: "
                  f"{len(sig)} of {int(np.isfinite(d['p']).sum())} tests (positive: {(sig['delta_tau'] > 0).sum()}, "
                  f"negative: {(sig['delta_tau'] < 0).sum()})", "",
                  md(sig[sig["metric"].isin(KEY)][["subject", "m", "metric", "delta_tau", "ci_lo", "ci_hi", "p_holm"]]), ""]

    a, b = read(meta / "fig2_combo_summary_combo.csv"), read(meta / "fig2_combo_summary_main.csv")
    if a is not None and b is not None:
        j = a.merge(b, on=["subject", "m", "metric"], suffixes=("_combo", "_main"))
        j = j[np.isfinite(j["median_combo"]) & np.isfinite(j["median_main"])]
        if len(j) > 2:
            L += ["## 3. Check: combo design vs main-run suites", "",
                  f"Spearman of per-(subject, m, metric) medians: {j['median_combo'].corr(j['median_main'], method='spearman'):.3f} "
                  f"over {len(j)} cells; mean |difference| {np.abs(j['median_combo'] - j['median_main']).mean():.3f}.", ""]

    logs = sorted(glob.glob(str(out / "logs" / "*.log")))
    fails = []
    for p in logs:
        for line in open(p, errors="ignore"):
            if "FAILED" in line or "[warn]" in line or "Traceback" in line:
                fails.append(f"- {os.path.basename(p)}: {line.strip()[:200]}")
    L += ["## 4. Failures and warnings", ""] + (fails[:40] or ["- none"]) + [""]
    figs = sorted(glob.glob(str(meta / "fig3_rq2_trend_*.png")))
    L += ["## 5. Files", ""] + [f"- `{Path(p).relative_to(out)}`" for p in figs + sorted(glob.glob(str(meta / "*.csv")))]
    (out / f"OVERNIGHT_SUMMARY{C.SUFFIX}.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    bundle = out.parent / f"results_combo{C.SUFFIX}_bundle_{time.strftime('%Y%m%d_%H%M')}.tar.gz"
    with tarfile.open(bundle, "w:gz") as tar:
        for p in [f"OVERNIGHT_SUMMARY{C.SUFFIX}.md", "provenance.txt", "pip_freeze.txt", C.META_NAME, "cost", "logs", "suites/_summary.json"]:
            if (out / p).exists():
                tar.add(out / p, arcname=f"results_combo/{p}")
    print(f"[summary] {out / f'OVERNIGHT_SUMMARY{C.SUFFIX}.md'}\n[summary] bundle {bundle}", flush=True)


if __name__ == "__main__":
    main()
