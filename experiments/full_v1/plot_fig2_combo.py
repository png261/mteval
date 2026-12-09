"""Overnight step 4: Figure 2 as the outline asks (V-B, Hình 2).

One panel per subject (order of Table IV); x = number of MRs m; y = Kendall tau_b, median over MR
combinations, band = IQR (at m = Ms: over seeds). Colour = metric group (5 groups of Table II),
baselines in grey/black, cov_line dashed. MTcov_suite is not drawn at m = 1 (it equals the coverage of
that MR there; outline IV-B Đ3).

  python plot_fig2_combo.py --source combo
Output: results_combo/meta/fig3_rq2_trend_<source>.pdf/.png
"""

from __future__ import annotations

import argparse
import math

import pandas as pd

import common as C

ORDER = ["sqlite", "duckdb", "z3", "grep", "replace", "print_tokens", "print_tokens2",
         "schedule", "schedule2", "totinfo", "tcas"]
# metric: (label, group colour, linestyle)
STYLE = {
    "C_random":    ("Random", "0.6", ":"),
    "C_line":      ("cov_line", "black", "--"),
    "C_branch":    ("cov_branch", "0.35", "-"),
    "MC_line":     ("MC_line (2)", "tab:blue", "-"),
    "SCMD":        ("SCMD (2)", "tab:blue", "--"),
    "C_hit_diff":  ("mc_hit (3)", "tab:orange", "-"),
    "BFHD":        ("BFHD (3)", "tab:orange", "--"),
    "MTcov_suite": ("MTcoverage (4)", "tab:green", "-"),
    "TSDm":        ("TSDm (5)", "tab:purple", "-"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["combo", "main"], default="combo")
    a = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    f = pd.read_csv(C.OUT_DIR / C.META_NAME / f"fig2_combo_summary_{a.source}.csv")
    f = f[f["metric"].isin(STYLE)]
    f = f[~((f["metric"] == "MTcov_suite") & (f["m"] == 1))]
    subjects = [s for s in ORDER if s in set(f["subject"])]
    cols = len(subjects) if len(subjects) <= 5 else 4
    rows = math.ceil(len(subjects) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(7.2, 2.3) if rows == 1 else (3.2 * cols, 2.4 * rows), sharey=True, squeeze=False)
    for ax, s in zip(axes.flat, subjects):
        g = f[f["subject"] == s]
        for met, (label, col, ls) in STYLE.items():
            h = g[g["metric"] == met].sort_values("m")
            h = h[h["median"].notna()]
            if h.empty:
                continue
            ax.plot(h["m"], h["median"], color=col, ls=ls, marker="o", ms=2.5, lw=1, label=label)
            ax.fill_between(h["m"], h["q1"], h["q3"], color=col, alpha=0.12, lw=0)
        ax.axhline(0, color="grey", lw=0.5)
        ax.set_title(s, fontsize=8)
        ax.set_xticks(sorted(g["m"].unique()))
        ax.tick_params(labelsize=6)
    for ax in list(axes.flat)[len(subjects):]:
        ax.axis("off")
    for r in range(rows):
        axes[r][0].set_ylabel(r"Kendall $\tau_b$", fontsize=8)
    seen = {}
    for ax in axes.flat:
        for hd, lb in zip(*ax.get_legend_handles_labels()):
            seen.setdefault(lb, hd)
    order = [STYLE[m][0] for m in STYLE if STYLE[m][0] in seen]
    fig.legend([seen[lb] for lb in order], order, loc="lower center", fontsize=6, ncol=5 if rows == 1 else 2, bbox_to_anchor=(0.5, 0.0) if rows == 1 else None)
    if rows > 1: fig.supxlabel(f"number of MRs per suite (m), k = {C.MAIN_K}; line = median over MR combinations, band = IQR",
                  fontsize=8, y=0.17 if rows == 1 else 0.01)
    fig.tight_layout(rect=(0, 0.17, 1, 1) if rows == 1 else None)
    for ext in ("pdf", "png"):
        fig.savefig(C.OUT_DIR / C.META_NAME / f"fig3_rq2_trend_{a.source}.{ext}", dpi=200)
    print(f"[plot] wrote fig3_rq2_trend_{a.source}.pdf/.png", flush=True)


if __name__ == "__main__":
    main()
