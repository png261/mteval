"""Step 3: meta-metrics over the scored suites -> tables, figure data and report.md.

Outputs (results/meta/):
  tau_all.csv          tau_b and partial tau | C_line for every (subject, seed, k, m, metric, ground truth)
  table4_rq1.csv/.tex  k = 100, all MRs, 3 seeds pooled (300 suites): tau, Delta-tau vs C_line with 95% CI,
                       Holm-adjusted p (per subject), partial tau | C_line, DerSimonian-Laird pooled tau
  fig2_tau_vs_m.csv    tau vs number of MRs m (k = 100), mean / sd over seeds
  k_sensitivity.csv    tau at m = Ms for k = 25 / 50 / 100
  size_control.csv     m = Ms, k in {25, 50, 100} pooled: partial tau | size, fixed-size tau, incremental R2, logistic gain
  binary_outcome.csv   per-fault point- / rank-biserial (SIR seeded faults, SQLite real bugs), Table IV configuration
  registered_meta.csv  every registered (size-free) meta-metric at the Table IV configuration
  report.md

Undefined cells (constant metric or constant ground truth) are NaN and shown as '—', never as 0.

  python meta_eval.py [--jobs 8]
"""

from __future__ import annotations

import argparse
import json
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import common as C
from mteval.inference import dersimonian_laird_meta_analysis, holm_adjusted_pvalues
from mteval.meta_metrics import (META_METRICS, fixed_size_kendall, incremental_r2, kendall_tau,
                                 logistic_gain, paired_delta_tau, partial_kendall, per_fault_correlation)

KEYS = ["subject", "seed", "k", "m", "suite_id", "mrs"]
EPS = 1e-12
TABLE_KS = [C.MAIN_K, 25]          # Table IV at k = 100 (main) and k = 25 (less coverage saturation)
EXACT, NEAR = 1 - 1e-9, 0.995       # Spearman thresholds for duplicate / near-duplicate metrics
# canonical name kept when metrics are exact duplicates (first match wins; else alphabetical)
CANONICAL = ["C_line", "C_branch", "C_func", "MC_line", "MC_branch", "MC_func", "C_common", "C_hit_diff", "C_gain",
             "MTcov_suite", "A_kMR1_line", "A_kMR1_branch", "A_kMR1_func", "A_kMR2_line", "A_kMR3_line", "SCMD", "BCMD"]
TABLE4_METRICS = ["C_random", "C_line", "C_branch", "C_func", "MTcov_suite", "C_hit_diff", "C_gain", "C_common",
                  "A_kMR1_line", "A_kMR2_line", "C_kMR2_line", "MC_line", "MC_branch", "MC_func",
                  "BCMD", "SCMD", "TD_levenshtein", "TD_tfidf", "TSDm"]


# ----------------------------------------------------------------------------- helpers
def defined(*arrs) -> bool:
    return all(len(a) >= 5 and np.all(np.isfinite(a)) and np.ptp(a) > EPS for a in arrs)


def tau(x, y) -> float:
    return kendall_tau(x, y)[0] if defined(x, y) else float("nan")


def ptau(x, y, z) -> float:
    if not defined(x, y):
        return float("nan")
    return partial_kendall(x, y, z) if defined(z) else kendall_tau(x, y)[0]


def finite(df, cols):
    return df[np.all(np.isfinite(df[cols].to_numpy(dtype=float)), axis=1)]


def load_subject(name):
    d = C.scores_dir(name)
    files = sorted(d.glob("s*_k*_m*.csv.gz"))
    if not files:
        return None, None, None
    cols = json.load(open(d / "columns.json"))
    frames, dets = [], []
    for f in files:
        frames.append(pd.read_csv(f))
        dets.append(np.load(str(f).replace(".csv.gz", ".faults.npz"))["detect"])
    return pd.concat(frames, ignore_index=True), np.vstack(dets), cols


# ----------------------------------------------------------------------------- per-subject work
def analyse(name):
    warnings.filterwarnings("ignore")
    df, det, cols = load_subject(name)
    if df is None:
        return name, None
    metrics = [m for m in cols["metrics"] if m in df.columns]
    ms = int(df["m"].max())
    out = {}

    # A. tau and partial tau for every group and ground truth
    rows = []
    for (seed, k, m), g in df.groupby(["seed", "k", "m"]):
        for gt in C.GROUND_TRUTHS:
            y = g[gt].to_numpy(float)
            z = g[C.BASELINE].to_numpy(float)
            for met in metrics:
                g2 = finite(g, [gt, met])
                x, yy = g2[met].to_numpy(float), g2[gt].to_numpy(float)
                g3 = finite(g, [gt, met, C.BASELINE])
                p3 = ptau(*(g3[c].to_numpy(float) for c in (met, gt, C.BASELINE)))
                rows.append({"subject": name, "seed": seed, "k": k, "m": m, "gt": gt, "metric": met,
                             "n": len(g2), "tau": tau(x, yy), "ptau_cline": p3,
                             "gt_constant": not defined(y[np.isfinite(y)]),
                             "metric_constant": not defined(x) if len(x) >= 5 else True})
    out["tau_all"] = pd.DataFrame(rows)

    # B. Table IV configuration: m = Ms, seeds pooled; k = 100 (main) and k = 25 (less saturation)
    rows, regs, bins = [], [], []
    for kk in TABLE_KS:
        sel = ((df["k"] == kk) & (df["m"] == ms)).to_numpy()
        t4 = df[sel].reset_index(drop=True)
        det4 = det[sel]
        krows = []
        for met in metrics:
            g2 = finite(t4, [C.MAIN_GT, met])
            x, y = g2[met].to_numpy(float), g2[C.MAIN_GT].to_numpy(float)
            g3 = finite(t4, [C.MAIN_GT, met, C.BASELINE])
            x3, y3, z = (g3[met].to_numpy(float), g3[C.MAIN_GT].to_numpy(float), g3[C.BASELINE].to_numpy(float))
            r = {"subject": name, "k": kk, "metric": met, "n": len(g2), "tau": tau(x, y), "ptau_cline": ptau(x3, y3, z),
                 "delta_tau": np.nan, "ci_lo": np.nan, "ci_hi": np.nan, "p": np.nan,
                 "tau_seed_mean": np.nanmean([tau(*finite(s_, [met, C.MAIN_GT])[[met, C.MAIN_GT]].to_numpy(float).T)
                                              for _, s_ in t4.groupby("seed")]) if len(t4) else np.nan}
            if met != C.BASELINE and defined(x3, y3) and defined(z):
                d, (lo, hi), p = paired_delta_tau(x3, z, y3, n_boot=C.N_BOOT, seed=2026)
                r.update(delta_tau=d, ci_lo=lo, ci_hi=hi, p=p)
            krows.append(r)
            if kk == C.MAIN_K and defined(x, y):
                reg = {"subject": name, "metric": met}
                for mm_name, mm in META_METRICS.items():
                    if not mm.needs_sizes:
                        try:
                            reg[mm_name] = float(mm.func(x, y, None))
                        except Exception:
                            reg[mm_name] = np.nan
                regs.append(reg)
            if kk == C.MAIN_K and det4.shape[1]:
                keep = np.isfinite(t4[met].to_numpy(float))
                for method in ("point_biserial", "rank_biserial"):
                    if keep.sum() >= 5 and np.ptp(t4[met].to_numpy(float)[keep]) > EPS:
                        res = per_fault_correlation(t4[met].to_numpy(float)[keep], det4[keep], method)
                        bins.append({"subject": name, "metric": met, "method": method, "mean": res["mean"],
                                     "median": res["median"], "n_used": res["n_used"], "n_faults": res["n_faults"]})
        kr = pd.DataFrame(krows)
        kr["p_holm"] = holm_adjusted_pvalues(kr["p"].to_numpy(float))
        rows.append(kr)
    out["table4"] = pd.concat(rows, ignore_index=True)
    out["registered"] = pd.DataFrame(regs)
    out["binary"] = pd.DataFrame(bins)

    # D. pairwise Spearman between metrics over all suites of this subject (duplicate detection)
    out["spearman"] = df[metrics].corr(method="spearman")
    out["constant"] = {m: not defined(df[m].to_numpy(float)[np.isfinite(df[m].to_numpy(float))]) for m in metrics}

    # C. size control: m = Ms, k pooled, one seed
    sc = df[(df["m"] == ms) & (df["seed"] == C.FIG2_SEED)]
    rows = []
    for met in metrics:
        gg = finite(sc, [C.MAIN_GT, met])
        x, y, s = gg[met].to_numpy(float), gg[C.MAIN_GT].to_numpy(float), gg["k"].to_numpy(float)
        ok = defined(x, y)
        rows.append({"subject": name, "metric": met, "n": len(gg), "tau_raw": tau(x, y),
                     "partial_tau_size": partial_kendall(x, y, s) if ok else np.nan,
                     "fixed_size_tau": fixed_size_kendall(x, y, s) if ok else np.nan,
                     "incremental_r2": incremental_r2(x, y, s) if ok else np.nan,
                     "logistic_gain": logistic_gain(x, y, s) if ok and (y > 0).any() and not (y > 0).all() else np.nan})
    out["size"] = pd.DataFrame(rows)
    out["ms"] = ms
    out["n_suites"] = len(df)
    return name, out


# ----------------------------------------------------------------------------- duplicates
def find_duplicates(results, done):
    """Metrics that rank suites identically (exact) or almost (near) on every subject where both vary.

    exact: Spearman >= 1 - 1e-9 on every subject; near: >= 0.995 on every subject (and not exact).
    A metric constant on a subject is compared only with metrics also constant there.
    Returns (dup_map {metric: canonical}, table of groups / pairs).
    """
    mets = sorted(set().union(*[results[s]["spearman"].columns for s in done]))
    parent = {m: m for m in mets}

    def root(m):
        while parent[m] != m:
            m = parent[m]
        return m

    rows = []
    for i, a in enumerate(mets):
        for b in mets[i + 1:]:
            vals, ok = [], True
            for s in done:
                sp, const = results[s]["spearman"], results[s]["constant"]
                if a not in sp.columns or b not in sp.columns:
                    continue
                if const.get(a) or const.get(b):
                    if const.get(a) != const.get(b):
                        ok = False
                    continue
                v = sp.loc[a, b]
                if not np.isfinite(v):
                    ok = False
                    continue
                vals.append(v)
            if not ok or not vals:
                continue
            lo = min(vals)
            if lo >= NEAR:
                kind = "exact" if lo >= EXACT else "near"
                rows.append({"metric_a": a, "metric_b": b, "kind": kind, "min_spearman": lo, "subjects": len(vals)})
                if kind == "exact":
                    ra, rb = root(a), root(b)
                    if ra != rb:
                        parent[rb] = ra
    groups = {}
    for m in mets:
        groups.setdefault(root(m), []).append(m)
    dup_map = {}
    for members in groups.values():
        if len(members) < 2:
            continue
        pref = [c for c in CANONICAL if c in members]
        canon = pref[0] if pref else sorted(members)[0]
        for m in members:
            if m != canon:
                dup_map[m] = canon
    return dup_map, pd.DataFrame(rows, columns=["metric_a", "metric_b", "kind", "min_spearman", "subjects"])


def mark(df: pd.DataFrame, dup_map, col="metric") -> pd.DataFrame:
    df = df.copy()
    df["duplicate_of"] = df[col].map(dup_map).fillna("")
    return df


# ----------------------------------------------------------------------------- tables
DAGGER = "$^\\dagger$"
DUPMARK = "$^{\\equiv}$"


def fmt(v, dagger=False):
    return "—" if not np.isfinite(v) else f"{v:.2f}" + (DAGGER if dagger else "")


def pooled(t4: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (k, met), g in t4.groupby(["k", "metric"]):
        g = g[np.isfinite(g["tau"])]
        res = dersimonian_laird_meta_analysis(g["tau"].tolist(), g["n"].tolist())
        rows.append({"k": k, "metric": met, "pooled_tau": res["pooled_rho"], "ci_lo": res["ci_95"][0],
                     "ci_hi": res["ci_95"][1], "i2": res["i_squared"], "n_subjects": res["num_subjects"]})
    return pd.DataFrame(rows)


def latex_table4(t4, pool, subjects, k, mets, dup_map) -> str:
    t4, pool = t4[t4["k"] == k], pool[pool["k"] == k]
    head = " & ".join(["Metric"] + [s.replace("_", "\\_") for s in subjects] + ["Pooled"])
    dups = [m for m in mets if m in dup_map]
    lines = [f"% generated by experiments/full_v1/meta_eval.py; tau_b vs {C.MAIN_GT}, k={k}, all MRs, 3 seeds pooled",
             "% dagger: Delta-tau vs C_line > 0 with Holm-adjusted p < 0.05; '—' = undefined (constant)",
             "% equiv: ranks suites identically to another metric on every subject (duplicate): "
             + ", ".join(f"{m} = {dup_map[m]}" for m in dups),
             "\\begin{tabular}{l" + "r" * (len(subjects) + 1) + "}", "\\toprule", head + " \\\\", "\\midrule"]
    for met in mets:
        cells = [met.replace("_", "\\_") + (DUPMARK if met in dup_map else "")]
        for s in subjects:
            r = t4[(t4["metric"] == met) & (t4["subject"] == s)]
            if r.empty:
                cells.append("—")
                continue
            r = r.iloc[0]
            cells.append(fmt(r["tau"], np.isfinite(r["p_holm"]) and r["p_holm"] < 0.05 and r["delta_tau"] > 0))
        p = pool[pool["metric"] == met]
        cells.append(fmt(p.iloc[0]["pooled_tau"]) if len(p) else "—")
        lines.append(" & ".join(cells) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    if dups:
        lines.append("% footnote: $^{\\equiv}$ duplicate of: "
                     + "; ".join(f"{m.replace('_', chr(92) + '_')} $\\equiv$ {dup_map[m].replace('_', chr(92) + '_')}"
                                 for m in dups))
    return "\n".join(lines)


def md(df: pd.DataFrame, floatfmt=".3f") -> str:
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == "f":
            df[c] = df[c].map(lambda v: "—" if not np.isfinite(v) else format(v, floatfmt))
    head = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "|" + "---|" * len(df.columns)
    return "\n".join([head, sep] + ["| " + " | ".join(map(str, r)) + " |" for r in df.itertuples(index=False)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--subjects", nargs="*", default=C.SUBJECTS)
    a = ap.parse_args()
    outdir = C.OUT_DIR / C.META_NAME
    outdir.mkdir(parents=True, exist_ok=True)

    with ProcessPoolExecutor(a.jobs) as ex:
        results = dict(ex.map(analyse, a.subjects))
    done = [s for s in a.subjects if results.get(s) is not None]
    missing = [s for s in a.subjects if results.get(s) is None]
    cat = lambda key: pd.concat([results[s][key] for s in done], ignore_index=True)

    dup_map, dup_pairs = find_duplicates(results, done)
    dup_pairs.to_csv(outdir / "duplicates.csv", index=False)
    pd.DataFrame(sorted(dup_map.items()), columns=["metric", "duplicate_of"]).to_csv(
        outdir / "duplicate_map.csv", index=False)

    tau_all, t4, reg, binr, size = cat("tau_all"), cat("table4"), cat("registered"), cat("binary"), cat("size")
    ms = {s: results[s]["ms"] for s in done}
    mark(tau_all, dup_map).to_csv(outdir / "tau_all.csv", index=False)
    mark(t4, dup_map).to_csv(outdir / "table4_rq1.csv", index=False)
    mark(reg, dup_map).to_csv(outdir / "registered_meta.csv", index=False)
    (mark(binr, dup_map) if len(binr) else binr).to_csv(outdir / "binary_outcome.csv", index=False)
    mark(size, dup_map).to_csv(outdir / "size_control.csv", index=False)
    pool = pooled(t4)
    mark(pool, dup_map).to_csv(outdir / "table4_pooled.csv", index=False)

    all_mets = sorted(set(t4["metric"]), key=lambda m: -np.nan_to_num(
        pool[(pool["k"] == C.MAIN_K) & (pool["metric"] == m)]["pooled_tau"].max(), nan=-9))
    sel = [m for m in TABLE4_METRICS if m in set(t4["metric"])]
    for k in TABLE_KS:
        suffix = "" if k == C.MAIN_K else f"-k{k}"
        (outdir / f"table4-rq1{suffix}.tex").write_text(latex_table4(t4, pool, done, k, sel, dup_map))
        (outdir / f"table4-rq1{suffix}-full.tex").write_text(latex_table4(t4, pool, done, k, all_mets, dup_map))

    main_tau = tau_all[(tau_all["gt"] == C.MAIN_GT)]
    fig2 = (main_tau[main_tau["k"] == C.MAIN_K].groupby(["subject", "metric", "m"])["tau"]
            .agg(["mean", "std", "count"]).reset_index())
    fig2["Ms"] = fig2["subject"].map(ms)
    fig2["m_frac"] = fig2["m"] / fig2["Ms"]
    mark(fig2, dup_map).to_csv(outdir / "fig2_tau_vs_m.csv", index=False)
    ksens = main_tau[main_tau["m"] == main_tau["subject"].map(ms)]
    ksens = ksens.groupby(["subject", "metric", "k"])["tau"].mean().unstack("k").reset_index()
    mark(ksens, dup_map).to_csv(outdir / "k_sensitivity.csv", index=False)

    # report
    show = sel
    tk = t4[t4["k"] == C.MAIN_K]
    pk = pool[pool["k"] == C.MAIN_K]
    wide = tk[tk["metric"].isin(show)].pivot(index="metric", columns="subject", values="tau").reindex(show)
    wide = wide[[s for s in done]].reset_index()
    wide = wide.merge(pk[["metric", "pooled_tau", "i2"]], on="metric", how="left")
    wide["metric"] = [m + (f" (≡ {dup_map[m]})" if m in dup_map else "") for m in wide["metric"]]
    p25 = pool[pool["k"] == 25][["metric", "pooled_tau"]].rename(columns={"pooled_tau": "pooled_k25"})
    full = pk[["metric", "pooled_tau", "ci_lo", "ci_hi", "i2", "n_subjects"]].merge(p25, on="metric", how="left")
    full = mark(full, dup_map).sort_values("pooled_tau", ascending=False)
    sig = tk[np.isfinite(tk["p_holm"]) & (tk["p_holm"] < 0.05)]
    best, worse = sig[sig["delta_tau"] > 0], sig[sig["delta_tau"] < 0]
    groups = {}
    for m, c in dup_map.items():
        groups.setdefault(c, []).append(m)
    near = dup_pairs[dup_pairs["kind"] == "near"] if len(dup_pairs) else dup_pairs
    by_ms = fig2.groupby(["Ms", "metric", "m"])["mean"].mean().unstack("m")
    manifest = C.DATA_DIR / "manifests.sha256"
    rep = [
        "# Full v1 experiment — meta-metric results",
        "",
        f"- Subjects scored: {', '.join(done)}" + (f"; **missing**: {', '.join(missing)}" if missing else ""),
        f"- Suites: {sum(results[s]['n_suites'] for s in done)} (seeds {C.SEEDS}, k {C.KS}, m = 1..Ms, N = {C.N_SUITES})",
        f"- Ground truth: {C.MAIN_GT} (checks: {', '.join(C.GROUND_TRUTHS[1:])}); baseline for Δτ / partial τ: {C.BASELINE}",
        f"- Data manifest: `{manifest}` ({'present' if manifest.exists() else 'MISSING'})",
        "- '—' = undefined (constant metric or constant ground truth), never 0.",
        "- ≡ = duplicate: ranks suites identically to the named metric on every subject (all results are kept).",
        "",
        "## Duplicate metrics (kept in every table, marked ≡)",
        "",
        "\n".join(f"- `{c}` ≡ " + ", ".join(f"`{m}`" for m in sorted(ms_)) for c, ms_ in sorted(groups.items()))
        or "- none",
        "",
        "Near-duplicates (Spearman ≥ 0.995 on every subject, not exact):",
        "",
        md(near) if len(near) else "none",
        "",
        "## Table IV — Kendall τ_b vs ground truth (k = 100, all MRs, 3 seeds pooled)",
        "", md(wide), "",
        f"Significantly better than {C.BASELINE} (Δτ > 0, Holm p < 0.05): "
        + (", ".join(f"{r.metric}@{r.subject}" for r in best.itertuples()) or "none"),
        "",
        f"Significantly worse than {C.BASELINE}: " + (", ".join(f"{r.metric}@{r.subject}" for r in worse.itertuples()) or "none"),
        "",
        "## Pooled τ, all metrics (k = 100, with the k = 25 pooled τ for comparison)",
        "", md(full), "",
        "## Figure 2 data — mean τ vs m (k = 100), averaged within subjects with the same Ms",
        "", md(by_ms.reset_index()), "",
        "Per-subject values (with m/Ms): fig2_tau_vs_m.csv; plot with plot_fig2.py.",
        "",
        "Full results: tau_all.csv, table4_rq1.csv (k = 100 and 25), table4_pooled.csv, fig2_tau_vs_m.csv, "
        "k_sensitivity.csv, size_control.csv, binary_outcome.csv, registered_meta.csv, duplicates.csv, "
        "duplicate_map.csv, table4-rq1[-k25][-full].tex. Every file has a `duplicate_of` column.",
    ]
    (outdir / "report.md").write_text("\n".join(rep), encoding="utf-8")
    print(f"[meta] wrote {outdir}/report.md ({len(done)} subjects, missing: {missing or 'none'}; "
          f"{len(dup_map)} duplicate metrics marked)")


if __name__ == "__main__":
    main()
