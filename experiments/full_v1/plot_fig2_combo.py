"""Figure 2 as the outline asks (V-B, Hình 2).

One panel per subject (order of Table IV); x = number of MRs m; y = Kendall tau_b, median over MR
combinations, band = IQR (at m = Ms: over seeds). Colour = metric group (5 groups of Table II),
baselines in grey/black, cov_line dashed. Group 4 is k-MR (Fu et al. 2024, A_kMR1_branch); MTcov_suite was
drawn here until 2026-12-10 and is no longer one of the seven measures. Drawn at print size for a full-width figure (7.2 in): 1 row for up to
5 subjects, otherwise 2 rows of 6 with the legend in the free panel.

  python plot_fig2_combo.py --source combo
Output: <MTEVAL_OUT_DIR>/<meta dir>/fig3_rq2_trend_<source>.pdf/.png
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
    "A_kMR1_branch": ("k-MR, k=1 (4)", "tab:green", "-"),
    "TSDm":        ("TSDm (5)", "tab:purple", "-"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["combo", "main"], default="combo")
    a = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    meta = C.OUT_DIR / getattr(C, "META_NAME", "meta")
    f = pd.read_csv(meta / f"fig2_combo_summary_{a.source}.csv")
    f = f[f["metric"].isin(STYLE)]
    f = f[~((f["metric"] == "MTcov_suite") & (f["m"] == 1))]
    subjects = [s for s in ORDER if s in set(f["subject"])]
    one_row = len(subjects) <= 5
    cols = len(subjects) if one_row else 6
    rows = math.ceil(len(subjects) / cols)
    size = (7.2, 2.3) if one_row else (7.2, 1.65 * rows + 0.2)
    fig, axes = plt.subplots(rows, cols, figsize=size, sharey=True, squeeze=False)
    for ax, s in zip(axes.flat, subjects):
        g = f[f["subject"] == s]
        for met, (label, col, ls) in STYLE.items():
            h = g[g["metric"] == met].sort_values("m")
            h = h[h["median"].notna()]
            if h.empty:
                continue
            ax.plot(h["m"], h["median"], color=col, ls=ls, marker="o", ms=2, lw=0.9, label=label)
            ax.fill_between(h["m"], h["q1"], h["q3"], color=col, alpha=0.12, lw=0)
        ax.axhline(0, color="grey", lw=0.5)
        ax.set_title(s, fontsize=8, pad=2)
        ax.set_xticks(sorted(g["m"].unique()))
        ax.tick_params(labelsize=6, pad=1)
    free = list(axes.flat)[len(subjects):]
    for ax in free:
        ax.axis("off")
    for r in range(rows):
        axes[r][0].set_ylabel(r"Kendall $\tau_b$", fontsize=7)
    seen = {}
    for ax in axes.flat:
        for hd, lb in zip(*ax.get_legend_handles_labels()):
            seen.setdefault(lb, hd)
    order = [STYLE[m][0] for m in STYLE if STYLE[m][0] in seen]
    handles = [seen[lb] for lb in order]
    if one_row:
        fig.legend(handles, order, loc="lower center", fontsize=6, ncol=5, bbox_to_anchor=(0.5, 0.0))
        fig.tight_layout(rect=(0, 0.17, 1, 1))
    else:
        fig.tight_layout(h_pad=0.6, w_pad=0.4)
        free[0].legend(handles, order, loc="center", fontsize=6, frameon=False, ncol=1)
    for ext in ("pdf", "png"):
        fig.savefig(meta / f"fig3_rq2_trend_{a.source}.{ext}", dpi=200)
    plt.close(fig)
    print(f"[plot] wrote {meta}/fig3_rq2_trend_{a.source}.pdf/.png ({len(subjects)} subjects)", flush=True)


if __name__ == "__main__":
    main()
