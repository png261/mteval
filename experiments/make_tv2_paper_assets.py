#!/usr/bin/env python3
"""
Tables, number macros and the forest figure of the TV2 part of the arXiv short paper (paper/draft/arxiv-short/).

Every number in the TV2 text (sections/*/*-tv2-*.tex) is a macro defined in tables/tv2-numbers.tex, so the prose cannot drift away from the
results. Inputs are the outputs of the TV2 evaluation (run_tv2_meta_eval.py, analyze_tv2_meta_eval.py, analyze_tv2_rq1_rq2.py, analyze_tv2_rq3_mh.py):

    python experiments/make_tv2_paper_assets.py [--inp experiments/outputs/tv2_eval_v5] [--paper ../paper/draft/arxiv-short]

Writes in --paper:
    tables/tv2-numbers.tex      \\newcommand macros (\\tv<Metric><Design><K><Field>, see below)
    tables/table5-tv2-delta.tex delta tau against C_line (Cross, k = 25 / 100, within-MR)
    tables/table6-tv2-mh.tex    Mantel-Haenszel odds ratio per subject
    tables/table7-tv2-meta.tex  audit of the TV2 meta-metrics
    figures/fig4-tv2-forest-src.tex (+ fig4-tv2-forest.pdf when pdflatex or tectonic is installed)
Macro names: \\tv + metric alias + design (X Cross, W Within pooled, M within each MR) + k (Tf = 25, Hd = 100) + field
(D delta tau, Lo / Hi CI, P Holm p, Np subjects with delta > 0, Nci / Nneg subjects whose bootstrap CI is above / below 0).
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scipy import stats  # noqa: E402
from summarize_tv2_eval import R, health  # noqa: E402

ALIAS = {"MC_line": "MCline", "MC_branch": "MCbranch", "MC_func": "MCfunc", "MC_perMR": "MCpermr", "MC_pairmean": "MCpairmean",
         "C_diff_entropy": "Cdiffent", "C_sub": "Csub", "C_pair": "Cpair", "BCMD": "BCMD", "SCMD": "SCMD", "SFHD": "SFHD", "SFMD": "SFMD",
         "BFHD": "BFHD", "BFMD": "BFMD", "ED_cosine": "EDcos", "ED_jaccard": "EDjac", "ED_weighted": "EDwt"}
DES = {"X": "X", "W": "W", "WMR": "M"}
KK = {25: "Tf", 100: "Hd"}
SUBJ = ["tcas", "totinfo", "replace", "schedule", "schedule2", "print_tokens", "print_tokens2", "grep", "sqlite", "duckdb", "z3"]
NAME = {"tcas": "tcas", "totinfo": "tot\\_info", "replace": "replace", "schedule": "schedule", "schedule2": "schedule2", "print_tokens": "print\\_tokens",
        "print_tokens2": "print\\_tokens2", "grep": "grep", "sqlite": "SQLite", "duckdb": "DuckDB", "z3": "Z3"}
TEX_NAME = {m: m.replace("_", "\\_") for m in ALIAS}
HEADER = "% Sinh tự động bởi code/experiments/make_tv2_paper_assets.py từ {inp}; KHÔNG sửa tay (chạy lại script).\n% Người phụ trách: TV2 (A. Quang Anh)\n"


def num(x, d=2, sign=False):
    """Vietnamese decimal comma; unicode-free minus for T5."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "--"
    r = round(float(x), d)
    s = f"{abs(r):.{d}f}".replace(".", ",")
    if r < 0:
        return "$-$" + s
    return ("+" + s) if (sign and r > 0) else s


def pct(x, d=0):
    return num(100 * x, d) + "\\%"


def build(inp: Path, paper: Path):
    T = inp / "tables"
    pooled, dsub = pd.read_csv(T / "RQ1_delta_pooled.csv"), pd.read_csv(T / "RQ1_delta_subject.csv")
    reg, regd = pd.read_csv(T / "RQ2_regression.csv"), pd.read_csv(T / "RQ2_regression_design.csv")
    mhs, mhp = pd.read_csv(T / "RQ3_mh_subject.csv"), pd.read_csv(T / "RQ3_mh_pooled.csv").iloc[0]
    meta, P = pd.read_csv(inp / "meta.csv"), pd.read_csv(T / "W2_pooled_meta.csv")
    suites = pd.read_csv(inp / "suites.csv.gz", usecols=["subject", "metric", "gt", "score"])
    info = json.loads((inp / "run_info.json").read_text())
    mac = {}

    def put(name, value):
        assert name.isalpha(), name
        mac[name] = value

    # ---------------------------------------------------------------- set-up
    put("tvNsubj", str(meta.subject.nunique()))
    put("tvNcells", str(len(meta) // meta.metric.nunique()))
    put("tvNsuitesCell", str(info["params"]["suites"]))
    put("tvNseeds", str(len(info["params"]["seeds"])))
    put("tvBoot", "1000")
    put("tvBootMH", "300")
    put("tvGTmin", "{:,}".format(min(v["n_gt_mutants"] for v in info["subjects"].values())).replace(",", "."))
    put("tvGTmax", "{:,}".format(max(v["n_gt_mutants"] for v in info["subjects"].values())).replace(",", "."))
    base = suites[suites.metric == "MC_line"]
    put("tvNsuites", "{:,}".format(len(suites[~suites.metric.str.startswith("CTRL")]) // suites[~suites.metric.str.startswith("CTRL")].metric.nunique()).replace(",", "."))
    put("tvZeroMS", str(int((base["gt"] == 0).sum())))
    put("tvMaxMS", num(base["gt"].max(), 3))
    big = suites[suites.metric.isin(["BCMD", "SCMD", "SFMD", "SFHD", "BFMD", "BFHD"])]
    put("tvCountMax", "{:,}".format(int(big.score.max())).replace(",", "."))
    real_m = meta[~meta.metric.str.startswith("CTRL")]
    assert set(real_m.saturation_rate.dropna().round(6)) == {1.0} and set(real_m.false_security_rate.dropna().round(6)) == {0.0}
    put("tvSatCells", pct(real_m.saturation_rate.notna().mean()))
    put("tvFsCells", pct(real_m.false_security_rate.notna().mean()))
    w2 = pd.read_csv(T / "W2_design.csv")
    w2 = w2[w2.metric.isin(R)]
    mrl = pd.read_csv(T / "RQ3_mr_level.csv").groupby(["subject", "metric"]).mr_level_spearman.mean().rename("mr_level").reset_index()
    z = w2.merge(mrl, on=["subject", "metric"]).dropna(subset=["W_pooled", "W_perMR", "mr_level", "X_dirichlet"])
    mc1 = meta[(meta.metric == "MC_line") & (meta.m.astype(str) == "1")]
    for sid, nm in (("z3", "Zthree"), ("grep", "Grep")):
        put("tvDistinct" + nm, num(mc1[mc1.subject == sid].gt_distinct.mean(), 0))
    put("tvNpairsRho", str(len(z)))
    put("tvRhoMR", num(stats.spearmanr(z.W_pooled, z.mr_level).statistic, 2))
    put("tvRhoPerMR", num(stats.spearmanr(z.W_pooled, z.W_perMR).statistic, 2))
    put("tvRhoCross", num(stats.spearmanr(z.W_pooled, z.X_dirichlet).statistic, 2))

    # ---------------------------------------------------------------- delta tau against C_line
    put("tvNcmp", str(len(pooled)))
    put("tvNholm", str(int((pooled.p_holm < 0.05).sum())))
    put("tvPholmMin", num(pooled.p_holm.min(), 2))
    put("tvIsqMin", num(pooled.I2.min(), 2))
    put("tvTauSqMax", num(pooled.tau2.max(), 2))
    put("tvNciAbove", str(int(pooled.decision.str.startswith("chưa kết luận (CI >").sum())))
    for _, r in pooled.iterrows():
        if r.metric not in ALIAS:
            continue
        b = "tv" + ALIAS[r.metric] + DES[r.design] + KK[int(r.k)]
        put(b + "D", num(r.pooled, 2, True))
        put(b + "Lo", num(r.ci_lo, 2, True))
        put(b + "Hi", num(r.ci_hi, 2, True))
        put(b + "P", num(r.p_holm, 2))
        put(b + "Np", str(int(r.n_pos)))
        put(b + "Ns", str(int(r.n_subjects)))
        put(b + "Psign", num(r.sign_p, 3))
    for (m, d, k), g in dsub.groupby(["metric", "design", "k"]):
        if m not in ALIAS:
            continue
        b = "tv" + ALIAS[m] + DES[d] + KK[int(k)]
        put(b + "Nci", str(int((g.ci_lo > 0).sum())))
        put(b + "Nneg", str(int((g.ci_hi < 0).sum())))
    t = dsub[(dsub.metric == "MC_line") & (dsub.design == "X") & (dsub.subject == "totinfo")]
    for k in (25, 100):
        put("tvTotinfoMCline" + KK[k], num(t[t.k == k].dtau.iloc[0], 2, True))
    mc_m = pooled[(pooled.design == "WMR") & pooled.metric.isin(["MC_line", "MC_branch", "MC_func", "C_diff_entropy", "C_sub"])]
    put("tvMCwmrMin", num(mc_m.pooled.min(), 2, True))
    put("tvMCwmrMax", num(mc_m.pooled.max(), 2, True))
    dist_m = pooled[(pooled.design == "WMR") & pooled.metric.isin(["MC_pairmean", "BCMD", "SCMD", "ED_cosine", "ED_jaccard", "ED_weighted"])]
    put("tvDistwmrMin", num(dist_m.pooled.min(), 2, True))
    put("tvDistwmrMax", num(dist_m.pooled.max(), 2, True))
    fq = pooled[(pooled.design == "W") & pooled.metric.isin(["BFHD", "SFHD", "BFMD", "SFMD"])]
    put("tvFreqWMin", num(fq.pooled.min(), 2, True))
    put("tvFreqWMax", num(fq.pooled.max(), 2, True))

    # ---------------------------------------------------------------- RQ2 regressions
    c = reg[(reg.metric == "MC_line") & (reg.target == "dtau")].set_index("term")
    put("tvRegMClineDk", num(c.loc["k100", "coef"], 2, True))
    put("tvRegMClineDm", num(c.loc["m", "coef"], 2, True))
    c = reg[(reg.metric == "MC_branch") & (reg.target == "dtau")].set_index("term")
    put("tvRegMCbranchDk", num(c.loc["k100", "coef"], 2, True))
    put("tvRegMCbranchDm", num(c.loc["m", "coef"], 2, True))
    dl = reg[(reg.target == "dtau") & (reg.term == "logloc")]
    put("tvRegLocStable", str(int(dl.stable.sum())))
    put("tvRegNmetric", str(reg.metric.nunique()))
    for tgt, nm in (("tau", "T"), ("dtau", "D")):
        x = regd[(regd.target == tgt) & (regd.term == "Cross (so với Within)")]
        put("tvCross" + nm + "N", str(int((~x.stable).sum())))
    for m in ("MC_line", "C_sub", "SFHD", "BFHD"):
        x = regd[(regd.metric == m) & (regd.target == "tau") & (regd.term == "Cross (so với Within)")].iloc[0]
        put("tvCrossT" + ALIAS[m], num(x.coef, 2, True))
    xm = regd[(regd.target == "tau") & (regd.term == "Cross (so với Within)") & regd.metric.isin(["MC_line", "MC_branch", "C_sub", "BFHD", "SFHD", "BFMD"])]
    put("tvCrossTMin", num(xm.coef.max(), 2, True))
    put("tvCrossTMax", num(xm.coef.min(), 2, True))
    for term, nm in (("tier LARGE (so với SIR)", "Large"), ("tier grep (so với SIR)", "Grep"), ("số MR của subject (mỗi MR thêm)", "M"), ("k = 100 (so với 25)", "K")):
        x = regd[(regd.target == "tau") & (regd.term == term)]
        put("tvStab" + nm, str(int(x.stable.sum())))
    wid = regd[(regd.term == "tier LARGE (so với SIR)") & (regd.target == "tau")]
    put("tvTierHalfMin", num(((wid.ci_hi - wid.ci_lo) / 2).min(), 1))
    put("tvTierHalfMax", num(((wid.ci_hi - wid.ci_lo) / 2).max(), 1))

    # ---------------------------------------------------------------- Mantel-Haenszel
    ok = mhs.dropna(subset=["or"])
    put("tvMHor", num(mhp["or"], 2))
    put("tvMHlo", num(mhp.ci_lo, 2))
    put("tvMHhi", num(mhp.ci_hi, 2))
    put("tvMHIsq", num(mhp.I2, 2))
    put("tvMHn", str(int(mhp.n_subjects)))
    put("tvMHgt", str(int((ok.boot_ci_lo > 1).sum())))
    put("tvMHlt", str(int((ok.boot_ci_hi < 1).sum())))
    put("tvMHnone", str(int(mhs["or"].isna().sum())))
    put("tvMHorMin", num(ok[ok.boot_ci_hi < 1]["or"].min(), 2))
    put("tvMHorMax", num(ok[ok.boot_ci_hi < 1]["or"].max(), 2))
    put("tvMHidentTot", pct(mhs[mhs.subject == "totinfo"].share_pairs_identical_arms.iloc[0]))
    for s in SUBJ:
        r = mhs[mhs.subject == s].iloc[0]
        if not np.isnan(r["or"]):
            put("tvMHor" + s.replace("_", "").replace("2", "Two").replace("3", "Three"), num(r["or"], 2))

    # ---------------------------------------------------------------- meta-metric audit
    Wh = health(P, ["subject", "k", "seed"]).set_index("meta")
    Xh = health(meta[meta.scenario == "X:dirichlet"], ["subject", "k", "seed"]).set_index("meta")
    for nm, h in (("W", Wh), ("X", Xh)):
        for mm in ("fault_revelation_lift", "false_security_rate", "saturation_rate"):
            put("tvDef" + nm + {"fault_revelation_lift": "Fr", "false_security_rate": "Fs", "saturation_rate": "Sr"}[mm], pct(h.loc[mm, "defined"]))
    rows = [("kendall_tau", "$\\tau_b$", "giữ (chính)"), ("concordance_ratio", "concordance\\_ratio", "gộp với $\\tau_b$"), ("auc_roc", "auc\\_roc", "giữ"),
            ("a12_median_split", "a12\\_median\\_split", "bỏ (trùng AUC)"), ("top10_precision", "top10\\_precision", "cần $\\ge 10^3$ bộ test"),
            ("selection_regret", "selection\\_regret", "bỏ (nhiễu)"), ("lift_per_mutant", "lift\\_per\\_mutant", "dùng thay fault\\_revelation"),
            ("false_alarm_rate", "false\\_alarm\\_rate", "sửa định nghĩa"), ("coeff_of_variation", "coeff\\_of\\_variation", "chỉ ở mức MR"),
            ("fault_revelation_lift", "fault\\_revelation\\_lift", "suy biến ($=0$)"), ("false_security_rate", "false\\_security\\_rate", "suy biến"),
            ("saturation_rate", "saturation\\_rate", "suy biến")]

    def cell(h, mm, col, f):
        return f(h.loc[mm, col]) if mm in h.index and not np.isnan(h.loc[mm, col]) else "--"

    lines = []
    for mm, label, reco in rows:
        d_ = f"{cell(Wh, mm, 'defined', lambda v: num(100 * v, 0))}/{cell(Xh, mm, 'defined', lambda v: num(100 * v, 0))}"
        o_ = f"{cell(Wh, mm, 'oracle>noise', lambda v: num(100 * v, 0))}/{cell(Xh, mm, 'oracle>noise', lambda v: num(100 * v, 0))}"
        s_ = f"{cell(Wh, mm, 'seed_rel', lambda v: num(v, 2))}/{cell(Xh, mm, 'seed_rel', lambda v: num(v, 2))}"
        lines.append(f"    {label} & {d_} & {o_} & {s_} & {reco} \\\\")
    (paper / "tables/table7-tv2-meta.tex").write_text(HEADER.format(inp=inp) + r"""\begin{table}[t]
  \centering
  \caption{Kiểm tra các meta-metric của TV2 bằng ba cách đo đối chứng (oracle, nhiễu, đảo ngược). Mỗi ô: Within\,/\,Cross. ``Xác định'': \% ô có giá trị;
           ``Oracle$>$nhiễu'': \% ô mà meta-metric đánh giá oracle tốt hơn nhiễu; ``Tin cậy'': tương quan thứ hạng giữa hai seed.}
  \label{tab:tv2-meta}
  \setlength{\tabcolsep}{3pt}
  \resizebox{\linewidth}{!}{%
  \begin{tabular}{lccll}
    \toprule
    Meta-metric & Xác định (\%) & Oracle$>$nhiễu (\%) & Tin cậy & Khuyến nghị \\
    \midrule
""" + "\n".join(lines) + r"""
    \bottomrule
  \end{tabular}}
\end{table}
""", encoding="utf8")

    # ---------------------------------------------------------------- table 5 (delta tau)
    TM = ["MC_line", "MC_branch", "MC_func", "C_diff_entropy", "C_sub", "BFHD", "SFHD", "BFMD", "BCMD", "ED_cosine", "C_pair"]

    def pv(k, d, m):
        return pooled[(pooled.k == k) & (pooled.design == d) & (pooled.metric == m)].iloc[0]

    rows5 = []
    for m in TM:
        a, b, c = pv(25, "X", m), pv(100, "X", m), pv(100, "WMR", m)
        rows5.append(f"    \\texttt{{{TEX_NAME[m]}}} & {num(a.pooled, 2, True)} & {num(b.pooled, 2, True)} [{num(b.ci_lo, 2, True)}; {num(b.ci_hi, 2, True)}] & "
                     f"{num(b.p_holm, 2)} & {int(b.n_pos)}/{int(b.n_subjects)} & {num(c.pooled, 2, True)} \\\\")
    (paper / "tables/table5-tv2-delta.tex").write_text(HEADER.format(inp=inp) + r"""\begin{table}[t]
  \centering
  \caption{$\Delta\tau=\tau(\text{cách đo})-\tau(\covline)$, gộp """ + mac["tvNsubj"] + r""" hệ thống bằng random effects (CI 95\% kiểu Hartung--Knapp). Cross-MR ở $k=25$ và $k=100$;
           cột cuối: trong từng MR, $k=100$. $p_{\text{Holm}}$ hiệu chỉnh trên 17 cách đo; ``\#$\Delta\tau>0$'': số hệ thống có $\Delta\tau>0$.}
  \label{tab:tv2-delta}
  \setlength{\tabcolsep}{3pt}
  \resizebox{\linewidth}{!}{%
  \begin{tabular}{lcccccc}
    \toprule
    Cách đo & $\Delta\tau$ ($k{=}25$) & $\Delta\tau$ ($k{=}100$) [CI 95\%] & $p_{\text{Holm}}$ & \#$\Delta\tau{>}0$ & $\Delta\tau$ trong MR \\
    \midrule
""" + "\n".join(rows5) + r"""
    \bottomrule
  \end{tabular}}
\end{table}
""", encoding="utf8")

    # ---------------------------------------------------------------- table 6 (Mantel-Haenszel)
    rows6 = []
    for s in SUBJ:
        r = mhs[mhs.subject == s].iloc[0]
        if np.isnan(r["or"]):
            rows6.append(f"    {NAME[s]} & {pct(r.share_pairs_identical_arms)} & -- & -- & không xác định \\\\")
        else:
            kind = "$>1$" if r.boot_ci_lo > 1 else ("$<1$" if r.boot_ci_hi < 1 else "CI chứa 1")
            rows6.append(f"    {NAME[s]} & {pct(r.share_pairs_identical_arms)} & {num(100 * r.kill_rate_differential, 1)} / {num(100 * r.kill_rate_common, 1)} & "
                         f"{num(r['or'], 2)} [{num(r.boot_ci_lo, 2)}; {num(r.boot_ci_hi, 2)}] & {kind} \\\\")
    rows6.append("    \\midrule")
    rows6.append(f"    Gộp ({int(mhp.n_subjects)} hệ thống) & & & {num(mhp['or'], 2)} [{num(mhp.ci_lo, 2)}; {num(mhp.ci_hi, 2)}] & CI chứa 1 \\\\")
    (paper / "tables/table6-tv2-mh.tex").write_text(HEADER.format(inp=inp) + r"""\begin{table}[t]
  \centering
  \caption{Odds ratio Mantel--Haenszel (OR) của việc một cặp kill mutant khi dòng mã của mutant ở vùng vi sai (đúng một bên chạy tới) so với vùng chung (cả hai bên).
           Strata: (mutant, MR). CI: bootstrap theo mutant; hàng cuối: random effects. ``Cặp y hệt'': \% cặp mà hai bên chạy cùng các dòng.}
  \label{tab:tv2-mh}
  \setlength{\tabcolsep}{3pt}
  \resizebox{\linewidth}{!}{%
  \begin{tabular}{lcccl}
    \toprule
    Hệ thống & Cặp y hệt & Kill (\%): vi sai / chung & OR [CI 95\%] & OR \\
    \midrule
""" + "\n".join(rows6) + r"""
    \bottomrule
  \end{tabular}}
\end{table}
""", encoding="utf8")

    # ---------------------------------------------------------------- forest figure (TikZ, compiled to PDF like fig1)
    ys = list(range(len(SUBJ), -1, -1))
    pts = []
    for yi, s in zip(ys, SUBJ + ["POOLED"]):
        for k, off, style in ((25, 0.17, "open"), (100, -0.17, "full")):
            if s == "POOLED":
                r = pv(k, "X", "MC_line")
                lo, hi, d = r.ci_lo, r.ci_hi, r.pooled
            else:
                r = dsub[(dsub.subject == s) & (dsub.k == k) & (dsub.design == "X") & (dsub.metric == "MC_line")].iloc[0]
                lo, hi, d = r.ci_lo, r.ci_hi, r.dtau
            pts.append((yi + off, lo, hi, d, style, s == "POOLED"))
    xs = 6.0
    tik = []
    tik.append(f"\\fill[gray!18] ({-0.05 * xs:.3f},-0.7) rectangle ({0.05 * xs:.3f},{len(SUBJ) + 0.7});")
    tik.append(f"\\draw[gray] (0,-0.7) -- (0,{len(SUBJ) + 0.7});")
    for t_ in (-0.4, -0.2, 0, 0.2, 0.4, 0.6):
        tik.append(f"\\draw ({t_ * xs:.3f},-0.7) -- ({t_ * xs:.3f},-1.1) node[below,font=\\scriptsize,inner sep=1pt] {{{str(t_).replace('.', ',')}}};")
    tik.append(f"\\draw ({-0.45 * xs:.3f},-0.7) -- ({0.65 * xs:.3f},-0.7);")
    for yi, s in zip(ys, SUBJ + ["POOLED"]):
        lab = "\\textbf{Gộp (random effects)}" if s == "POOLED" else NAME[s]
        tik.append(f"\\node[anchor=east,font=\\scriptsize] at ({-0.46 * xs:.3f},{yi}) {{{lab}}};")
    for y, lo, hi, d, style, pool in pts:
        col = "blue!70!black" if style == "full" else "orange!85!black"
        tik.append(f"\\draw[{col},line width=0.5pt] ({lo * xs:.3f},{y:.2f}) -- ({hi * xs:.3f},{y:.2f});")
        if pool:
            tik.append(f"\\node[diamond,fill={col},inner sep=1.6pt] at ({d * xs:.3f},{y:.2f}) {{}};")
        elif style == "full":
            tik.append(f"\\node[circle,fill={col},inner sep=1.1pt] at ({d * xs:.3f},{y:.2f}) {{}};")
        else:
            tik.append(f"\\node[circle,draw={col},fill=white,inner sep=1.1pt] at ({d * xs:.3f},{y:.2f}) {{}};")
    tik.append(f"\\node[font=\\scriptsize] at ({0.1 * xs:.3f},-3.4) {{$\\Delta\\tau$ của \\texttt{{MC\\_line}} so với \\texttt{{cov\\_line}} (Cross-MR)}};")
    tik.append(f"\\node[circle,draw=orange!85!black,fill=white,inner sep=1.1pt] at ({-0.40 * xs:.3f},{len(SUBJ) + 1.8}) {{}}; \\node[anchor=west,font=\\scriptsize] at ({-0.38 * xs:.3f},{len(SUBJ) + 1.8}) {{$k=25$}};")
    tik.append(f"\\node[circle,fill=blue!70!black,inner sep=1.1pt] at ({-0.20 * xs:.3f},{len(SUBJ) + 1.8}) {{}}; \\node[anchor=west,font=\\scriptsize] at ({-0.18 * xs:.3f},{len(SUBJ) + 1.8}) {{$k=100$}};")
    tik.append(f"\\node[diamond,fill=black,inner sep=1.6pt] at ({0.05 * xs:.3f},{len(SUBJ) + 1.8}) {{}}; \\node[anchor=west,font=\\scriptsize] at ({0.07 * xs:.3f},{len(SUBJ) + 1.8}) {{gộp}};")
    tik.append(f"\\fill[gray!18] ({0.30 * xs:.3f},{len(SUBJ) + 1.5}) rectangle ({0.34 * xs:.3f},{len(SUBJ) + 2.1}); \\node[anchor=west,font=\\scriptsize] at ({0.35 * xs:.3f},{len(SUBJ) + 1.8}) {{$\\pm0{{,}}05$}};")
    src = HEADER.format(inp=inp) + r"""% Nguồn TikZ của figures/fig4-tv2-forest.pdf (TV2).
% Build: pdflatex fig4-tv2-forest-src.tex && mv fig4-tv2-forest-src.pdf fig4-tv2-forest.pdf  (chạy trong figures/)
\documentclass[border=2pt]{standalone}
\usepackage{iftex}
\ifPDFTeX
  \usepackage[T5]{fontenc}
  \usepackage[utf8]{inputenc}
  \usepackage{mathptmx}
\else
  \usepackage{fontspec}
  \setmainfont{texgyretermes}[Extension=.otf, UprightFont=*-regular, BoldFont=*-bold, ItalicFont=*-italic, BoldItalicFont=*-bolditalic, NFSSFamily=ptm]
\fi
\usepackage[vietnamese]{babel}
\usepackage{tikz}
\usetikzlibrary{shapes.geometric}
\begin{document}
\begin{tikzpicture}[x=1cm,y=0.36cm]
""" + "\n".join("  " + t_ for t_ in tik) + "\n\\end{tikzpicture}\n\\end{document}\n"
    (paper / "figures/fig4-tv2-forest-src.tex").write_text(src, encoding="utf8")
    exe = shutil.which("pdflatex") or shutil.which("tectonic")
    if exe:
        f = paper / "figures"
        cmd = [exe, "fig4-tv2-forest-src.tex"] if "pdflatex" in exe else [exe, "-X", "compile", "fig4-tv2-forest-src.tex"]
        subprocess.run(cmd, cwd=f, check=True, capture_output=True)
        (f / "fig4-tv2-forest-src.pdf").replace(f / "fig4-tv2-forest.pdf")
        for ext in (".aux", ".log"):
            (f / f"fig4-tv2-forest-src{ext}").unlink(missing_ok=True)
        print("[+] figures/fig4-tv2-forest.pdf")
    else:
        print("[!] no pdflatex/tectonic: compile figures/fig4-tv2-forest-src.tex by hand")

    body = "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in sorted(mac.items()))
    (paper / "tables/tv2-numbers.tex").write_text(HEADER.format(inp=inp) + body, encoding="utf8")
    print(f"[+] {len(mac)} macros, 3 tables, 1 figure in {paper}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inp", type=Path, default=Path("experiments/outputs/tv2_eval_v5"))
    ap.add_argument("--paper", type=Path, default=Path("../paper/draft/arxiv-short"))
    a = ap.parse_args()
    build(a.inp, a.paper)


if __name__ == "__main__":
    main()
