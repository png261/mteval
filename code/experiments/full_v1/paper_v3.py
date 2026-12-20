"""Paper v3 analysis: one primary analysis with the system as the unit (18/12/2026).

Reads the committed per-system tau_b of the main run (results/meta/table4_rq1.csv, tau_all.csv), the share of pairs whose
two arms run identically (TV2 run, tv2_v5/results/tables/RQ3_mh_subject.csv) and, optionally, extra per-system tau_b
computed from score files (--extra, e.g. the TD score of Giramata et al. on replace). No suite is rescored here.

Design (fixed in docs/PROTOCOL.md before this script was run on the final data):
  * baseline C_branch (C_line reported alongside); k = 100, m = Ms, seeds pooled, ground truth MS_mt_rel_strict
  * one measure per original paper: MC_line (Ba), BCMD (Cao), A_kMR3_branch (Fu, k = 3 recommended for branch coverage),
    TD_giramata = TD_lexical + TD_tfidf (Giramata, 2 of 6 components), TSDm (Feldt)
  * per system: delta = tau_b(X) - tau_b(baseline); pooled over systems: mean, t-based 95% CI (n - 1 df), t-test p;
    Holm over the measures that have >= 3 systems; label: better / equivalent (CI inside +-0.05) / not better (CI upper
    bound reported) / worse
  * RQ3: OLS of delta(MC_line) on the share of identical-arm pairs (post hoc)

  python paper_v3.py [--extra extra_tau.csv] [--paper ../../../paper/content]
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
META = HERE / "results" / "meta"
OUT = HERE / "results" / "meta_v3"
TV2 = HERE.parent / "tv2_v5" / "results" / "tables"

GT = "MS_mt_rel_strict"
BASE, BASE2 = "C_branch", "C_line"
PRIMARY = {  # measure -> (paper, label in the paper)
    "MC_line": ("Ba et al.", "MC$_{line}$"),
    "BCMD": ("Cao et al.", "BCMD"),
    "A_kMR3_branch": ("Fu et al.", "k-MR"),
    "TD_giramata": ("Giramata et al.", "TD"),
    "TSDm": ("Feldt et al.", "TSDm"),
}
VARIANTS = ["MC_branch", "MC_func", "SCMD", "BFHD", "SFHD", "A_kMR1_branch", "A_kMR2_branch", "TD_levenshtein",
            "TD_lexical", "TD_tfidf", "C_hit_diff", "MTcov_suite", "C_random"]
MARGIN = 0.05
MIN_SYSTEMS = 3


def load_tau(extra: Path | None) -> pd.DataFrame:
    t4 = pd.read_csv(META / "table4_rq1.csv")[["subject", "k", "metric", "tau"]]
    if extra is not None and extra.exists():
        ex = pd.read_csv(extra)[["subject", "k", "metric", "tau"]]
        t4 = pd.concat([t4[~t4.set_index(["subject", "k", "metric"]).index.isin(ex.set_index(["subject", "k", "metric"]).index)], ex])
    return t4.dropna(subset=["tau"])


def deltas(t4: pd.DataFrame, metric: str, base: str, k: int) -> pd.Series:
    w = t4[t4["k"] == k].pivot_table(index="subject", columns="metric", values="tau")
    if metric not in w or base not in w:
        return pd.Series(dtype=float)
    return (w[metric] - w[base]).dropna()


def pool(d: pd.Series) -> dict:
    n = len(d)
    r = {"n": n, "mean": float(d.mean()) if n else np.nan, "lo": np.nan, "hi": np.nan, "p": np.nan,
         "pos": int((d > 0).sum()), "sd": float(d.std(ddof=1)) if n > 1 else np.nan}
    if n >= 2:
        se = d.std(ddof=1) / math.sqrt(n)
        q = stats.t.ppf(0.975, n - 1)
        r.update(lo=r["mean"] - q * se, hi=r["mean"] + q * se, p=float(2 * stats.t.sf(abs(r["mean"] / se), n - 1)) if se > 0 else np.nan)
    return r


def holm(p: list[float]) -> list[float]:
    idx = [i for i, v in enumerate(p) if np.isfinite(v)]
    order = sorted(idx, key=lambda i: p[i])
    out, run = [np.nan] * len(p), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(order) - rank) * p[i]))
        out[i] = run
    return out


def label(r: dict) -> str:
    if r["n"] < MIN_SYSTEMS:
        return "not testable"
    if np.isfinite(r.get("p_holm", np.nan)) and r["p_holm"] < 0.05:
        return "better" if r["mean"] > 0 else "worse"
    if -MARGIN < r["lo"] and r["hi"] < MARGIN:
        return "equivalent"
    if r["hi"] < 0:
        return "worse (unadjusted)"
    return "not better" if r["hi"] < 0.10 else "inconclusive"


def rq1(t4: pd.DataFrame, base: str, k: int) -> pd.DataFrame:
    rows = []
    for m, (paper, lab) in PRIMARY.items():
        d = deltas(t4, m, base, k)
        rows.append({"metric": m, "paper": paper, "label_tex": lab, "baseline": base, "k": k, **pool(d),
                     "per_system": ";".join(f"{s}={v:+.3f}" for s, v in d.items())})
    df = pd.DataFrame(rows)
    test = df["n"] >= MIN_SYSTEMS
    df["p_holm"] = np.nan
    df.loc[test, "p_holm"] = holm(df.loc[test, "p"].tolist())
    df["verdict"] = [label(r) for r in df.to_dict("records")]
    return df


def leave_one_out(t4: pd.DataFrame) -> pd.DataFrame:
    """RQ1 recomputed (mean, CI, Holm, verdict) with each system left out in turn."""
    cols = ["left_out", "metric", "n", "mean", "lo", "hi", "p", "p_holm", "verdict"]
    r = pd.concat([rq1(t4[t4["subject"] != s], BASE, 100).assign(left_out=s) for s in NAMES])
    used = {(s, m) for m in PRIMARY for s in deltas(t4, m, BASE, 100).index}
    return r[[k in used for k in zip(r["left_out"], r["metric"])]][cols]


def common_systems(t4: pd.DataFrame) -> pd.DataFrame:
    """RQ1 recomputed on the systems shared by MC, BCMD and k-MR, and on those also shared by TSDm, so the means compare like with like."""
    out = []
    for ms in (["MC_line", "BCMD", "A_kMR3_branch"], ["MC_line", "BCMD", "A_kMR3_branch", "TSDm"]):
        shared = set.intersection(*(set(deltas(t4, m, BASE, 100).index) for m in ms))
        r = rq1(t4[t4["subject"].isin(shared) & t4["metric"].isin([*ms, BASE])], BASE, 100)
        out.append(r[r["metric"].isin(ms)].assign(systems=" ".join(sorted(shared))))
    return pd.concat(out)[["n", "metric", "mean", "lo", "hi", "p", "p_holm", "verdict", "systems"]]


def robustness(t4: pd.DataFrame) -> pd.DataFrame:
    ta = pd.read_csv(META / "tau_all.csv")
    ms = ta.groupby("subject")["m"].max()
    ta = ta[ta["m"] == ta["subject"].map(ms)]
    rows = []
    # Alternative ground truths: tau_all.csv holds per-seed tau only, so tau is averaged over the 3 seeds here
    # (the primary analysis pools the 300 suites); with MS_mt_rel_strict the two differ by < 0.004 for MC_line.
    for gt in ("MS_mt_rel", "MS_mt_min"):
        g = ta[(ta["gt"] == gt) & (ta["k"] == 100)].groupby(["subject", "metric"])["tau"].mean().reset_index()
        g["k"] = 100
        for m in PRIMARY:
            rows.append({"variant": f"gt={gt}", "metric": m, **pool(deltas(g, m, BASE, 100))})
    for base, k in ((BASE2, 100), (BASE, 25)):
        for m in PRIMARY:
            rows.append({"variant": f"baseline={base},k={k}", "metric": m, **pool(deltas(t4, m, base, k))})
    for m in VARIANTS:
        rows.append({"variant": "other variant", "metric": m, **pool(deltas(t4, m, BASE, 100))})
    return pd.DataFrame(rows)



# ---------------------------------------------------------------- RQ2 (v3, 19/12): protocol factors, baseline-free
RQ2_MEASURES = ["MC_line", "BCMD", "A_kMR3_branch", "TSDm", "C_branch", "C_line"]
COMBO = HERE / "results_combo" / "meta"


def _mean_ci(d: pd.Series) -> dict:
    """Mean change over systems with a t-based 95% CI (system = unit, as in RQ1)."""
    d = d.dropna()
    n = len(d)
    if n < 2:
        return {"n": n, "mean": d.mean() if n else np.nan, "lo": np.nan, "hi": np.nan}
    q = stats.t.ppf(0.975, n - 1)
    se = d.std(ddof=1) / np.sqrt(n)
    return {"n": n, "mean": d.mean(), "lo": d.mean() - q * se, "hi": d.mean() + q * se, "pos": int((d > 0).sum())}


def rq2(t4: pd.DataFrame) -> pd.DataFrame:
    """Change of tau_b(X, MS) caused by each protocol choice, per system, then mean + t CI over systems.

    pooling: m = 1, tau over all combination suites (MRs pooled) minus the median over MRs of the within-MR tau,
             both on the same suites (results_combo/meta/pooling_m1.csv, from pooling_m1.py).
    allocation: all-MR suites, k = 100, Dirichlet MR shares minus uniform draws (tv2_v5/results/meta.csv, seed mean;
             the tv2 run scored no C_branch, k-MR or TSDm).
    n_mrs:   within-combination median tau at m = M_s minus at m = 1.
    size_k:  tau at k = 100 minus at k = 25 (table4_rq1.csv, m = M_s).
    """
    rows = []
    cc = pd.read_csv(COMBO / "fig2_combo_combo.csv")
    cc = cc[cc["part"] == "pooled"]
    within = cc.groupby(["subject", "m", "metric"])["tau"].median()
    pl = pd.read_csv(COMBO / "pooling_m1.csv").pivot_table(index=["subject", "metric"], columns="part", values="tau")
    pooling = pl["pooled"] - pl["within (median)"]
    ms = cc.groupby("subject")["Ms"].first()
    tv = pd.read_csv(TV2.parent / "meta.csv")
    tv = tv[(tv["k"] == 100) & tv["scenario"].isin(["X:dirichlet", "X:all"])]
    tvm = tv.groupby(["scenario", "subject", "metric"])["kendall_tau"].mean()
    t4i = t4.set_index(["subject", "k", "metric"])["tau"]
    for m in RQ2_MEASURES:
        f = {}
        f["pooling"] = pd.Series({s: pooling.get((s, m), np.nan) for s in ms.index})
        f["allocation"] = pd.Series({s: tvm.get(("X:dirichlet", s, m), np.nan) - tvm.get(("X:all", s, m), np.nan)
                                     for s in ms.index})
        f["n_mrs"] = pd.Series({s: within.get((s, int(ms[s]), m), np.nan) - within.get((s, 1, m), np.nan) for s in ms.index})
        f["size_k"] = pd.Series({s: t4i.get((s, 100, m), np.nan) - t4i.get((s, 25, m), np.nan) for s in ms.index})
        for name, d in f.items():
            rows.append({"factor": name, "metric": m, **_mean_ci(d)})
    return pd.DataFrame(rows)


R3_METRICS = [("MC_line", "MC", "MC"), ("BCMD", "BCMD", "BCMD"), ("A_kMR3_branch", "KMR", "k-MR"), ("TSDm", "TSD", "TSDm")]


def rq3(t4: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per measure: spread of the per-system delta tau and OLS slope on the share of identical pairs."""
    ident = pd.read_csv(TV2 / "RQ3_mh_subject.csv").set_index("subject")["share_pairs_identical_arms"]
    wide = pd.DataFrame({"identical": ident})
    rows = []
    for metric, tag, _ in R3_METRICS:
        d = deltas(t4, metric, BASE, 100).dropna()
        wide[metric] = d
        x = ident.reindex(d.index)
        lr = stats.linregress(x, d)
        q = stats.t.ppf(0.975, len(d) - 2)
        rows.append({"metric": metric, "tag": tag, "n": len(d), "sd": d.std(), "min": d.min(), "max": d.max(),
                     "helps": int((d >= 0.10).sum()), "worse": int((d <= -0.10).sum()),
                     "slope10": lr.slope * 0.1, "slope10_lo": (lr.slope - q * lr.stderr) * 0.1,
                     "slope10_hi": (lr.slope + q * lr.stderr) * 0.1, "p": lr.pvalue, "r": lr.rvalue})
    wide = wide.loc[[s for s in wide.index if s in set(ORDER)]]
    return wide.reset_index(names="subject"), pd.DataFrame(rows)


MODERATORS = [("share_identical_sides", "identical"), ("share_reached", "reached"), ("share_crash_only_kills", "crash")]


def rq3_moderators(wide: pd.DataFrame) -> pd.DataFrame:
    """OLS slope of the per-system delta tau on each characteristic alone, per 10 percentage points (post hoc, no Holm)."""
    x = pd.read_csv(TV2 / "FU_moderator_data.csv").set_index("subject")
    d = wide.set_index("subject")
    rows = []
    for metric, _, _ in R3_METRICS:
        y = d[metric].dropna()
        for col, name in MODERATORS:
            v = x[col].reindex(y.index)
            r = {"metric": metric, "characteristic": name, "n": len(y), "n_nonzero": int((v > 0).sum())}
            if v.nunique() > 1:
                lr = stats.linregress(v, y)
                q = stats.t.ppf(0.975, len(y) - 2) * lr.stderr
                r.update(slope10=lr.slope * 0.1, slope10_lo=(lr.slope - q) * 0.1, slope10_hi=(lr.slope + q) * 0.1, p=lr.pvalue)
            rows.append(r)
    return pd.DataFrame(rows)


def systems_needed(r: dict) -> float:
    """Systems needed for the 95% CI of the mean delta to exclude 0 with 80% power (normal approximation)."""
    if not (np.isfinite(r["mean"]) and r["mean"] > 0 and np.isfinite(r["sd"])):
        return np.nan
    return math.ceil(((1.96 + 0.84) * r["sd"] / r["mean"]) ** 2)


def fmt(v: float, sign: bool = True, nd: int = 2) -> str:
    if not np.isfinite(v):
        return "--"
    if sign and abs(v) < 0.5 * 10 ** -nd:
        v = 0.0  # no "-0.00"
    s = f"{v:+.{nd}f}" if sign else f"{v:.{nd}f}"
    return s.replace("-", "$-$")


def macros(main: pd.DataFrame, line: pd.DataFrame, rob: pd.DataFrame, r3: pd.DataFrame, decomp: pd.DataFrame, comma: bool) -> str:
    def num(v: float, sign: bool = True, nd: int = 2) -> str:
        s = fmt(v, sign, nd)
        return s.replace(".", "{,}") if comma else s

    names = {"MC_line": "MC", "BCMD": "BCMD", "A_kMR3_branch": "KMR", "TD_giramata": "TD", "TSDm": "TSD"}
    out = ["% Generated by code/experiments/full_v1/paper_v3.py; do not edit by hand."]
    for df, tag in ((main, ""), (line, "Line")):
        for r in df.to_dict("records"):
            n = names[r["metric"]] + tag
            out += [f"\\newcommand{{\\vD{n}}}{{{num(r['mean'])}}}", f"\\newcommand{{\\vLo{n}}}{{{num(r['lo'])}}}",
                    f"\\newcommand{{\\vHi{n}}}{{{num(r['hi'])}}}", f"\\newcommand{{\\vN{n}}}{{{r['n']}}}",
                    f"\\newcommand{{\\vPos{n}}}{{{r['pos']}}}",
                    f"\\newcommand{{\\vPH{n}}}{{{num(r['p_holm'], False)}}}",
                    f"\\newcommand{{\\vP{n}}}{{{num(r['p'], False, 3)}}}"]
    mc = main.set_index("metric").loc["MC_line"].to_dict()
    out.append(f"\\newcommand{{\\vNeedMC}}{{{systems_needed(mc)}}}")
    for r in r3.to_dict("records"):
        t = r["tag"]
        out += [f"\\newcommand{{\\vRsd{t}}}{{{num(r['sd'], False)}}}", f"\\newcommand{{\\vRmin{t}}}{{{num(r['min'])}}}",
                f"\\newcommand{{\\vRmax{t}}}{{{num(r['max'])}}}", f"\\newcommand{{\\vRhelps{t}}}{{{r['helps']}}}",
                f"\\newcommand{{\\vRworse{t}}}{{{r['worse']}}}", f"\\newcommand{{\\vRn{t}}}{{{r['n']}}}",
                f"\\newcommand{{\\vRslope{t}}}{{{num(r['slope10'], nd=3)}}}", f"\\newcommand{{\\vRslopeLo{t}}}{{{num(r['slope10_lo'], nd=3)}}}",
                f"\\newcommand{{\\vRslopeHi{t}}}{{{num(r['slope10_hi'], nd=3)}}}", f"\\newcommand{{\\vRp{t}}}{{{num(r['p'], False)}}}"]
    dd = decomp.set_index("step")
    out += [f"\\newcommand{{\\vDirichlet}}{{{num(dd.loc['b', 'delta'])}}}", f"\\newcommand{{\\vUniform}}{{{num(dd.loc['c', 'delta'])}}}"]
    return "\n".join(out) + "\n"


def table(main: pd.DataFrame, rob: pd.DataFrame, lang: str) -> str:
    vi = lang == "vi"
    num = (lambda v: fmt(v).replace(".", "{,}")) if vi else fmt
    verdict = {"better": ("hơn", "better"), "worse": ("kém hơn", "worse"), "equivalent": ("tương đương", "equivalent"),
               "not better": ("không tốt hơn", "not better"), "inconclusive": ("chưa kết luận", "inconclusive"),
               "worse (unadjusted)": ("không tốt hơn$^{*}$", "not better$^{*}$"), "not testable": ("không kiểm định được", "not testable")}
    rows = []
    for r in main.to_dict("records"):
        ci = f"[{num(r['lo'])}; {num(r['hi'])}]" if r["n"] >= 2 else ("(chỉ replace)" if vi else "(replace only)")
        ph = fmt(r["p_holm"], False).replace(".", "{,}") if vi else fmt(r["p_holm"], False)
        rows.append(f"    {r['label_tex']} & {r['paper'].replace(' et al.', ' và cộng sự') if vi else r['paper']} & {r['n']} & {num(r['mean'])} {ci} & {r['pos']}/{r['n']} & {ph} & "
                    f"{verdict[r['verdict']][0 if vi else 1]} \\\\")
    if vi:
        head = "Cách đo & Bài gốc & Số hệ thống & $\\Delta\\tau$ trung bình [95\\% CI] & Dương & $p_{\\mathrm{Holm}}$ & Kết luận"
        cap = ("So sánh năm cách đo đã công bố với \\covbranch{} ($k = 100$, hệ thống là đơn vị phân tích). "
               "Không cách đo nào hơn \\covbranch{} một cách đáng tin. "
               "$^{*}$CI nằm dưới 0 nhưng không qua Holm. Dương: số hệ thống có $\\Delta\\tau > 0$ trước khi làm tròn.")
    else:
        head = "Measure & Original paper & Systems & Mean $\\Delta\\tau$ [95\\% CI] & Positive & $p_{\\mathrm{Holm}}$ & Verdict"
        cap = ("The five published measures against \\covbranch{} ($k = 100$, the system is the unit of analysis). "
               "No measure beats \\covbranch{} reliably. "
               "$^{*}$CI below 0 but not significant after Holm. Positive: systems with $\\Delta\\tau > 0$ before rounding.")
    return ("% Generated by code/experiments/full_v1/paper_v3.py; do not edit by hand.\n\\begin{table*}[t]\n  \\centering\n"
            f"  \\caption{{{cap}}}\n  \\label{{tab:rq1-primary}}\n  \\small\n  \\resizebox{{\\ifdim\\width>\\textwidth\\textwidth\\else\\width\\fi}}{{!}}{{%\n  \\begin{{tabular}}{{llrlrrl}}\n    \\toprule\n    {head} \\\\\n"
            "    \\midrule\n" + "\n".join(rows) + "\n    \\bottomrule\n  \\end{tabular}}\n\\end{table*}\n")


ORDER = ["sqlite", "duckdb", "z3", "grep", "replace", "print_tokens", "print_tokens2", "schedule", "schedule2", "totinfo", "tcas"]
NAMES = {"sqlite": "SQLite", "duckdb": "DuckDB", "z3": "Z3", "grep": "grep", "replace": "replace", "print_tokens": "print\\_tokens",
         "print_tokens2": "print\\_tokens2", "schedule": "schedule", "schedule2": "schedule2", "totinfo": "tot\\_info", "tcas": "tcas"}


def table_rq3(wide: pd.DataFrame, r3: pd.DataFrame, lang: str) -> str:
    vi = lang == "vi"
    ps = pd.read_csv(OUT / "per_system_test.csv")  # per_system_test.py
    sig = set(map(tuple, ps.loc[ps["p_holm"] < 0.05, ["subject", "metric"]].to_numpy()))
    d = wide.set_index("subject")
    cols = [m for m, _, _ in R3_METRICS]
    rows = []
    for s in sorted(d.index, key=lambda x: d.loc[x, "identical"]):
        cells = [NAMES[s], f"{100 * d.loc[s, 'identical']:.0f}\\%"] + [fmt(d.loc[s, c]) + ("$^{\\dagger}$" if (s, c) in sig else "") for c in cols]
        rows.append("    " + " & ".join(cells) + " \\\\")
    rr = r3.set_index("metric")
    lab_sd, lab_hw, lab_sl = (("Độ lệch chuẩn", "Giúp / kém", "Hệ số góc") if vi else ("SD", "Helps / worse", "Slope"))
    foot = ["    \\midrule",
            "    " + " & ".join([lab_sd, ""] + [fmt(rr.loc[m, "sd"], False) for m in cols]) + " \\\\",
            "    " + " & ".join([lab_hw, ""] + [f"{rr.loc[m, 'helps']} / {rr.loc[m, 'worse']}" for m in cols]) + " \\\\",
            "    " + " & ".join([lab_sl, ""] + [fmt(rr.loc[m, "slope10"], nd=3) for m in cols]) + " \\\\"]
    body = "\n".join(rows + foot)
    if vi:
        body = body.replace(".", "{,}")
        head = "Hệ thống & Giống hệt & MC & BCMD & k-MR & TSDm"
        cap = ("$\\Delta\\tau$ của từng cách đo so với \\covbranch{} trên từng hệ thống, xếp theo tỷ lệ cặp mà hai bên chạy qua đúng cùng các dòng (Giống hệt). "
               "Giúp / kém: số hệ thống có $\\Delta\\tau \\ge +0{,}10$ / $\\le -0{,}10$ trước khi làm tròn. "
               "Hệ số góc: hồi quy bình phương tối thiểu của $\\Delta\\tau$ theo tỷ lệ Giống hệt, cho mỗi 10 điểm phần trăm (CI trong Mục~\\ref{sec:rq3}). --: không xác định. "
               "$^{\\dagger}$: có ý nghĩa sau Holm trong hệ thống đó.")
    else:
        head = "System & Identical & MC & BCMD & k-MR & TSDm"
        cap = ("$\\Delta\\tau$ of each measure against \\covbranch{} per system, ordered by the share of pairs whose two sides execute exactly the same lines (Identical). "
               "SD: standard deviation. Helps / worse: systems with $\\Delta\\tau \\ge +0.10$ / $\\le -0.10$ before rounding. "
               "Slope: least-squares regression of $\\Delta\\tau$ on the Identical share, per 10 percentage points (CIs in Section~\\ref{sec:rq3}). --: undefined. "
               "$^{\\dagger}$: significant after Holm within that system.")
    return ("% Generated by code/experiments/full_v1/paper_v3.py; do not edit by hand.\n\\begin{table}[t]\n  \\centering\n"
            f"  \\caption{{{cap}}}\n  \\label{{tab:rq3-identical}}\n  \\footnotesize\n  \\setlength{{\\tabcolsep}}{{4pt}}\n  \\begin{{tabular}}{{lrrrrr}}\n    \\toprule\n    {head} \\\\\n"
            "    \\midrule\n" + body + "\n    \\bottomrule\n  \\end{tabular}\n\\end{table}\n")


def table_rq3_moderators(m: pd.DataFrame, lang: str) -> str:
    vi = lang == "vi"
    mm = m.set_index(["metric", "characteristic"])
    rows = []
    for metric, _, lab in R3_METRICS:
        cells = [f"{lab} ({mm.loc[(metric, 'reached'), 'n']})"]
        for c in ("reached", "crash"):
            r = mm.loc[(metric, c)]
            cells.append(f"{fmt(r['slope10'], nd=3)} [{fmt(r['slope10_lo'], nd=3)}; {fmt(r['slope10_hi'], nd=3)}]" if np.isfinite(r["slope10"]) else "--")
        rows.append("    " + " & ".join(cells) + " \\\\")
    body = "\n".join(rows)
    if vi:
        body = body.replace(".", "{,}")
        cap = ("Hệ số góc [CI 95\\%] của $\\Delta\\tau$ theo tỷ lệ mutant được chạy tới và tỷ lệ mutant chỉ bị kill qua crash hoặc timeout, cho mỗi 10 điểm phần trăm, mỗi lần hồi quy một đặc điểm. "
               "Trong ngoặc: số hệ thống. --: đặc điểm bằng 0 ở mọi hệ thống.")
        head = ["Cách đo", "Được chạy tới", "Chỉ qua crash, timeout"]
    else:
        cap = ("Slope [95\\% CI] of $\\Delta\\tau$ on the share of mutants reached and the share of mutants killed only through crashes or timeouts, per 10 percentage points, one characteristic at a time. "
               "In parentheses: number of systems. --: the characteristic is 0 on every system.")
        head = ["Measure", "Reached", "Only crash, timeout"]
    return ("% Generated by code/experiments/full_v1/paper_v3.py; do not edit by hand.\n\\begin{table}[t]\n  \\centering\n"
            f"  \\caption{{{cap}}}\n  \\label{{tab:rq3-moderators}}\n  \\footnotesize\n  \\setlength{{\\tabcolsep}}{{3pt}}\n  \\begin{{tabular}}{{lll}}\n    \\toprule\n    "
            + " & ".join(head) + " \\\\\n    \\midrule\n" + body + "\n    \\bottomrule\n  \\end{tabular}\n\\end{table}\n")


def table_rq2(f: pd.DataFrame, lang: str) -> str:
    """Change of tau_b per protocol factor (mean over systems [95% t CI]; positive systems)."""
    vi = lang == "vi"
    cols = ["MC_line", "BCMD", "TSDm", "C_branch", "C_line"]  # k-MR (k=3) is defined only at m = M_s: one cell, given in the caption
    head_cols = ["MC$_{line}$", "BCMD", "TSDm", "\\covbranch", "\\covline"]
    labels = {"pooling": ("Gộp tổ hợp MR", "Pooling MR comb."),
              "allocation": ("Tỷ lệ MR ngẫu nhiên", "Random MR shares"),
              "n_mrs": ("Số MR", "Number of MRs"),
              "size_k": ("Kích thước bộ test $k$ (25 $\\to$ 100)", "Test suite size $k$ (25 $\\to$ 100)")}
    g = f.set_index(["factor", "metric"])
    rows = []
    for fac in ("pooling", "allocation", "n_mrs", "size_k"):
        cells = [labels[fac][0 if vi else 1]]
        for m in cols:
            if (fac, m) not in g.index or not np.isfinite(g.loc[(fac, m), "lo"]):
                cells.append("--")
                continue
            r = g.loc[(fac, m)]
            c = f"{fmt(r['mean'])} [{fmt(r['lo'])}; {fmt(r['hi'])}]"
            c = c.replace(".", "{,}") if vi else c
            cells.append(c)
        rows.append("    " + " & ".join(cells) + " \\\\")
    kmr = g.loc[("size_k", "A_kMR3_branch"), "mean"] if ("size_k", "A_kMR3_branch") in g.index else np.nan
    if vi:
        head = "Lựa chọn & " + " & ".join(head_cols)
        cap = ("Mức thay đổi của $\\tau_b$ do các lựa chọn còn lại của giao thức (không cố định kích thước: Mục~\\ref{sec:rq2}): trung bình qua các hệ thống [CI 95\\% theo $t$]. "
               "Gộp tổ hợp MR: gộp so với tách, ở $m=1$, trên cùng các bộ test; "
               "tỷ lệ MR ngẫu nhiên: Dirichlet so với rút đều, từ mọi MR; số MR: $m=M_s$ so với $m=1$, trong từng tổ hợp (trung vị qua các tổ hợp); "
               f"kích thước: $k=100$ so với $k=25$ (k-MR với $q=3$, chỉ tính ở $m=M_s$: {fmt(kmr).replace('.', '{,}')}). "
               "--: không tính được (phân tích tỷ lệ MR ngẫu nhiên không chấm TSDm và \\covbranch).")
    else:
        head = "Choice & " + " & ".join(head_cols)
        cap = ("Change of $\\tau_b$ caused by the other protocol choices (not fixing size: Section~\\ref{sec:rq2}): mean over systems [95\\% $t$ CI]. "
               "Pooling: pooled vs.\\ separated, at $m=1$, on the same test suites; "
               "random MR shares: Dirichlet vs.\\ uniform, drawn from all MRs; number of MRs: $m=M_s$ vs.\\ $m=1$, within each combination (median over combinations); "
               f"size: $k=100$ vs.\\ $k=25$ (k-MR with $q=3$, evaluated only at $m=M_s$: {fmt(kmr)}). "
               "--: not available (the analysis of random MR shares did not score TSDm or \\covbranch).")
    return ("% Generated by code/experiments/full_v1/paper_v3.py (rq2_factors.csv); do not edit by hand.\n\\begin{table*}[t]\n  \\centering\n"
            f"  \\caption{{{cap}}}\n  \\label{{tab:rq2-factors}}\n  \\footnotesize\n  \\setlength{{\\tabcolsep}}{{3pt}}\n"
            "  \\resizebox{\\ifdim\\width>\\textwidth\\textwidth\\else\\width\\fi}{!}{%\n  \\begin{tabular}{llllll}\n    \\toprule\n" f"    {head} \\\\\n    \\midrule\n" + "\n".join(rows) +
            "\n    \\bottomrule\n  \\end{tabular}}\n\\end{table*}\n")


def macros_rq2(f: pd.DataFrame, comma: bool) -> str:
    def num(v: float, sign: bool = True) -> str:
        s = fmt(v, sign)
        return s.replace(".", "{,}") if comma else s
    tags = {"pooling": "Pool", "allocation": "Alloc", "n_mrs": "Nmr", "size_k": "Size"}
    names = {"MC_line": "MC", "BCMD": "BCMD", "TSDm": "TSD", "C_branch": "Cbr", "C_line": "Cli", "A_kMR3_branch": "KMR"}
    out = []
    for r in f.dropna(subset=["lo"]).to_dict("records"):
        n = tags[r["factor"]] + names[r["metric"]]
        out += [f"\\newcommand{{\\v{n}}}{{{num(r['mean'])}}}", f"\\newcommand{{\\v{n}lo}}{{{num(r['lo'])}}}",
                f"\\newcommand{{\\v{n}hi}}{{{num(r['hi'])}}}", f"\\newcommand{{\\v{n}pos}}{{{int(r['pos'])}}}",
                f"\\newcommand{{\\v{n}n}}{{{int(r['n'])}}}"]
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extra", type=Path, default=META / "extra_tau.csv")
    ap.add_argument("--paper", type=Path, default=None, help="paper/content: writes tables/v3-numbers.tex and table5-rq1-primary.tex")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    t4 = load_tau(a.extra)
    main_ = rq1(t4, BASE, 100)
    line = rq1(t4, BASE2, 100)
    rob = robustness(t4)
    r3df, r3 = rq3(t4)
    decomp = pd.read_csv(TV2 / "FU_decomposition.csv")
    main_.to_csv(OUT / "rq1_primary.csv", index=False)
    line.to_csv(OUT / "rq1_primary_cline.csv", index=False)
    rob.to_csv(OUT / "rq1_robustness.csv", index=False)
    leave_one_out(t4).to_csv(OUT / "rq1_leave_one_out.csv", index=False, float_format="%.6g")
    common_systems(t4).to_csv(OUT / "rq1_common_systems.csv", index=False, float_format="%.6g")
    r3df.to_csv(OUT / "rq3_identical.csv", index=False)
    r2 = rq2(t4)
    r2.to_csv(OUT / "rq2_factors.csv", index=False)
    r3.to_csv(OUT / "rq3_regression.csv", index=False)
    mod = rq3_moderators(r3df)
    mod.to_csv(OUT / "rq3_moderators.csv", index=False, float_format="%.6g")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(main_.drop(columns=["per_system"]).round(3).to_string(index=False))
        print(line.drop(columns=["per_system"]).round(3).to_string(index=False))
        print(rob.round(3).to_string(index=False))
        print(r3.round(3).to_string(index=False))
        print(mod.round(3).to_string(index=False))
        print("systems needed for MC:", systems_needed(main_.set_index("metric").loc["MC_line"].to_dict()))
    if a.paper:
        for lang in ("vi", "en"):
            (a.paper / lang / "tables" / "v3-numbers.tex").write_text(macros(main_, line, rob, r3, decomp, lang == "vi") + macros_rq2(r2, lang == "vi"), encoding="utf-8")
            (a.paper / lang / "tables" / "table5-rq1-primary.tex").write_text(table(main_, rob, lang), encoding="utf-8")
            (a.paper / lang / "tables" / "table-rq2-factors.tex").write_text(table_rq2(r2, lang), encoding="utf-8")
            (a.paper / lang / "tables" / "table6-rq3-identical.tex").write_text(table_rq3(r3df, r3, lang), encoding="utf-8")
            (a.paper / lang / "tables" / "table-rq3-moderators.tex").write_text(table_rq3_moderators(mod, lang), encoding="utf-8")


if __name__ == "__main__":
    main()
