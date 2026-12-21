"""Figure 2: Kendall tau vs number of MRs per suite (k = 100), one panel per subject.

Reads results/meta/fig2_tau_vs_m.csv (written by meta_eval.py); writes
results/meta/fig2_tau_vs_m.pdf and .png. Needs matplotlib:
  ../../.venv/bin/python -m pip install matplotlib
  ../../.venv/bin/python plot_fig2.py [--metrics C_line MC_line ...]
"""

from __future__ import annotations

import argparse
import math

import pandas as pd

import common as C

DEFAULT = ["C_random", "C_line", "C_branch", "MTcov_suite", "MC_line", "C_hit_diff", "A_kMR2_line"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metrics", nargs="*", default=DEFAULT)
    a = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    f = pd.read_csv(C.OUT_DIR / C.META_NAME / "fig2_tau_vs_m.csv")
    f = f[f["metric"].isin(a.metrics)]
    dup = f.drop_duplicates("metric").set_index("metric")["duplicate_of"].fillna("").to_dict() \
        if "duplicate_of" in f.columns else {}
    subjects = [s for s in C.SUBJECTS if s in set(f["subject"])]
    cols = 4
    rows = math.ceil(len(subjects) / cols)
    colors = {m: plt.get_cmap("tab10")(i % 10) for i, m in enumerate(a.metrics)}   # fixed colour per metric
    fig, axes = plt.subplots(rows, cols, figsize=(3.2 * cols, 2.5 * rows), sharey=True, squeeze=False)
    for ax, s in zip(axes.flat, subjects):
        g = f[f["subject"] == s]
        for met in a.metrics:
            h = g[g["metric"] == met].sort_values("m")
            if h["mean"].notna().any():
                label = met + (f" (≡{dup[met]})" if dup.get(met) else "")
                ax.errorbar(h["m"], h["mean"], yerr=h["std"], marker="o", ms=3, lw=1, capsize=2, label=label,
                            color=colors[met])
        ax.axhline(0, color="grey", lw=0.5)
        ax.set_title(s, fontsize=9)
        ax.set_xticks(sorted(g["m"].unique()))
        ax.tick_params(labelsize=7)
    for ax in list(axes.flat)[len(subjects):]:
        ax.axis("off")
    axes[0][0].set_ylabel(r"Kendall $\tau_b$", fontsize=8)
    seen = {}
    for ax in axes.flat:                       # legend from all panels: a metric missing in one panel still appears
        for hd, lb in zip(*ax.get_legend_handles_labels()):
            seen.setdefault(lb, hd)
    order = [lb for m in a.metrics for lb in seen if lb.split(" (")[0] == m]
    fig.legend([seen[lb] for lb in order], order, loc="lower right", fontsize=7, ncol=2)
    fig.supxlabel("number of MRs per suite (m), k = 100; mean ± sd over 3 seeds", fontsize=8)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(C.OUT_DIR / C.META_NAME / f"fig2_tau_vs_m.{ext}", dpi=200)
    print(f"[fig2] wrote {C.OUT_DIR / 'meta'}/fig2_tau_vs_m.pdf/.png ({len(subjects)} subjects)")


if __name__ == "__main__":
    main()
