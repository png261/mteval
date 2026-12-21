"""Write results/SUMMARY.md: everything needed later to report the full v1 run.

Sections: provenance, dataset facts, experiment setup, runtime, main results (Table IV, pooled,
significance vs C_line, effect of m, k and ground-truth choice, size control, binary outcome),
undefined cells, failed metrics, file list. Every section is best-effort: a missing input is
reported, never fatal.

  python summarize.py            # reads results/, writes results/SUMMARY.md and a tar.gz bundle
"""

from __future__ import annotations

import collections
import glob
import json
import os
import re
import tarfile
import time
import traceback

import numpy as np
import pandas as pd

import common as C
from mteval.core.subject import GROUND_TRUTH_EXCLUDED_MRS

R = C.OUT_DIR
META = R / C.META_NAME
out: list[str] = []


def h(title):
    out.extend(["", f"## {title}", ""])


def section(fn):
    try:
        fn()
    except Exception as e:  # never let one section kill the summary
        out.append(f"> section failed: `{type(e).__name__}: {e}`")
        out.append("```\n" + traceback.format_exc(limit=3) + "```")


def md(df: pd.DataFrame, fmt=".3f") -> str:
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == "f":
            df[c] = df[c].map(lambda v: "—" if not np.isfinite(v) else format(v, fmt))
    lines = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(map(str, r)) + " |" for r in df.itertuples(index=False)]
    return "\n".join(lines)


def read(name):
    p = META / name
    return pd.read_csv(p) if p.exists() else None


# ----------------------------------------------------------------------------- sections
def provenance():
    h("1. Provenance")
    p = R / "provenance.txt"
    out.append("```\n" + (p.read_text().strip() if p.exists() else "provenance.txt missing") + "\n```")
    out.append(f"- Data dir: `{C.DATA_DIR}`; manifest copy: "
               f"`{'present' if (R / 'manifests.sha256').exists() else 'MISSING'}`")
    pf = R / "pip_freeze.txt"
    if pf.exists():
        keep = [l for l in pf.read_text().splitlines()
                if re.match(r"(numpy|scipy|pandas|statsmodels|mteval|rapidfuzz)\b", l, re.I)]
        out.append("- Key packages: " + ", ".join(f"`{l}`" for l in keep))
    out.append(f"- Summary written: {time.strftime('%Y-%m-%d %H:%M:%S %z')}")


def dataset():
    h("2. Dataset (published v1 packages, as used)")
    rows = []
    for s in C.SUBJECTS:
        d = C.subject_dir(s)
        if not d.exists():
            rows.append({"subject": s, "note": "NOT DOWNLOADED"})
            continue
        pairs, mr, valid = C.load_pairs(s)
        muts = json.load(open(d / "mutants_all.json"))
        killed = sum(1 for x in muts if x.get("kills"))
        left_out = {i for i, r in enumerate(mr) if r in GROUND_TRUTH_EXCLUDED_MRS.get(s, ())}
        strict = sum(1 for x in muts if set(x.get("kills") or []) - set(x.get("crashes") or [])
                     - set(x.get("timedout") or []) - left_out)
        pop = json.load(open(d / "population.json")).get("population")
        pop = pop if isinstance(pop, int) else (len(pop) if hasattr(pop, "__len__") else pop)
        fids, det = C.load_faults(s, len(valid), valid)
        srcs = any(k in pairs[0] for k in ("src_test", "source_id", "source", "src_id"))
        per_mr = collections.Counter(m for m, v in zip(mr, valid) if v)
        rows.append({"subject": s, "MRs": len(set(mr)), "pairs": len(valid), "valid": int(valid.sum()),
                     "min valid/MR": min(per_mr.values()), "source ids": "yes" if srcs else "no",
                     "mutants (run)": len(muts), "population": pop, "killed": killed, "killed strict": strict,
                     "faults": len(fids), "faults detectable": int(det.any(axis=1).sum()) if len(fids) else 0})
    out.append(md(pd.DataFrame(rows)))
    out.append("")
    out.append("- `killed strict` = killable mutants for the ground truth MS_mt_rel_strict (kills in crash/timeout cells and, for Z3, on SAE pairs removed); "
               "kill matrices restricted to valid pairs.")
    out.append("- `faults`: SIR seeded versions (`faults/v*.json`, built, strict kills) or SQLite real bugs "
               "(`realbugs.json`, status ok); `faults detectable` = detected by at least one valid pair.")
    out.append("- `mutants (run)` = mutants with kill data in `mutants_all.json`; `population` = all mutants Mull generated.")


def setup():
    h("3. Experiment setup")
    sj = R / "suites" / "_summary.json"
    info = json.load(open(sj)) if sj.exists() else {}
    cols = {}
    for s in C.SUBJECTS:
        f = C.scores_dir(s) / "columns.json"
        if f.exists():
            cols = json.load(open(f))
            break
    out[len(out):] = [f"- Seeds {info.get('seeds', C.SEEDS)}, k {info.get('ks', C.KS)}, N = {info.get('n_suites', C.N_SUITES)} "
            "suites per (subject, seed, k, m), m = 1..Ms with all MR combinations used in turn; "
            "⌊k/m⌋ pairs per MR, remainder to random MRs; valid pairs only.",
            f"- Ground truth: `{C.MAIN_GT}` (also {', '.join(C.GROUND_TRUTHS[1:])}); baseline `{C.BASELINE}`.",
            f"- Table IV: k = {C.MAIN_K}, m = Ms, 3 seeds pooled; Δτ by paired bootstrap over suites "
            f"(B = {C.N_BOOT}), Holm per subject; pooled τ: DerSimonian–Laird (Fisher z, approximate for Kendall τ).",
            "- Suites per subject: " + ", ".join(f"{k} {v['suites']}" for k, v in info.get("subjects", {}).items()),
            f"- Adequacy metrics scored ({len(cols.get('metrics', []))}): "
            + ", ".join(f"`{m}`" for m in cols.get("metrics", []))]


def runtime():
    h("4. Runtime")
    rows = []
    for s in C.SUBJECTS:
        d = C.scores_dir(s)
        files = sorted(d.glob("s*_k*_m*.csv.gz"), key=os.path.getmtime)
        if not (d / "columns.json").exists():
            continue
        # chunks reused from an earlier run are older than columns.json: start at the earliest chunk then
        start = min([os.path.getmtime(d / "columns.json")] + [os.path.getmtime(f) for f in files])
        end = os.path.getmtime(files[-1]) if files else float("nan")
        log = (R / "logs" / f"score_{s}.log")
        txt = log.read_text(errors="ignore") if log.exists() else ""
        rss = re.findall(r"Maximum resident set size \(kbytes\): (\d+)", txt)
        t = json.load(open(d / "timing.json")) if (d / "timing.json").exists() else {}
        slow = ", ".join(f"{k} {v / 60:.0f}m" for k, v in list(t.items())[:3])
        rows.append({"subject": s, "chunks": len(files), "start": time.strftime("%m-%d %H:%M", time.localtime(start)),
                     "end": time.strftime("%m-%d %H:%M", time.localtime(end)) if files else "-",
                     "wall (h)": (end - start) / 3600 if files else float("nan"),
                     "metric CPU (h)": sum(t.values()) / 3600,
                     "max RSS (GB)": max(map(int, rss)) / 1e6 if rss else float("nan"),
                     "slowest metrics": slow})
    df = pd.DataFrame(rows)
    out.append(md(df, ".2f"))
    if len(df):
        out.append(f"\n- Total metric CPU time: {df['metric CPU (h)'].sum():.1f} h; "
                   f"wall-clock of the scoring step ≈ {df['wall (h)'].max():.1f} h (subjects in parallel).")
    tot = collections.Counter()
    for f in glob.glob(str(R / "scores" / "*" / "timing.json")):
        tot.update(json.load(open(f)))
    if tot:
        top = pd.DataFrame(tot.most_common(10), columns=["metric", "CPU (h)"])
        top["CPU (h)"] = top["CPU (h)"] / 3600
        out[len(out):] = ["", "Most expensive metrics (all subjects):", "", md(top, ".2f")]
    runs = sorted((R / "logs").glob("run_*_full.log"))
    if runs:
        txt = runs[-1].read_text(errors="ignore")
        stamps = re.findall(r"== (.+?) mode=|== finished (.+?)\. Report", txt)
        out.append(f"\n- Run log: `{runs[-1].name}`; markers: {stamps}")


def results():
    h("5. Main results — Table IV (Kendall τ_b vs MS_mt_rel_strict, k = 100, all MRs, 3 seeds pooled)")
    t4, pool = read("table4_rq1.csv"), read("table4_pooled.csv")
    if t4 is None:
        out.append("table4_rq1.csv missing (meta_eval did not finish?)")
        return
    if "k" in t4.columns:
        t4 = t4[t4["k"] == C.MAIN_K]
    if pool is not None and "k" in pool.columns:
        p25 = pool[pool["k"] == 25].set_index("metric")["pooled_tau"].rename("pooled_k25")
        pool = pool[pool["k"] == C.MAIN_K]
    else:
        p25 = None
    wide = t4.pivot(index="metric", columns="subject", values="tau")
    wide = wide[[s for s in C.SUBJECTS if s in wide.columns]]
    if pool is not None:
        wide = wide.join(pool.set_index("metric")[["pooled_tau", "ci_lo", "ci_hi", "i2", "n_subjects"]])
        if p25 is not None:
            wide = wide.join(p25)
        if "duplicate_of" in pool.columns:
            wide = wide.join(pool.set_index("metric")["duplicate_of"].fillna(""))
        wide = wide.sort_values("pooled_tau", ascending=False)
    out.append(md(wide.reset_index()))
    out.append("")
    sig = t4[np.isfinite(t4["p_holm"]) & (t4["p_holm"] < 0.05)]
    better = sig[sig["delta_tau"] > 0].groupby("metric")["subject"].apply(list)
    worse = sig[sig["delta_tau"] < 0].groupby("metric")["subject"].apply(list)
    out.append(f"**Significantly better than {C.BASELINE}** (Δτ > 0, Holm p < 0.05):")
    out[len(out):] = [f"- `{m}`: {', '.join(v)}" for m, v in better.items()] or ["- none"]
    out.append(f"\n**Significantly worse than {C.BASELINE}:**")
    out[len(out):] = [f"- `{m}`: {', '.join(v)}" for m, v in worse.items()] or ["- none"]
    pt = t4.pivot(index="metric", columns="subject", values="ptau_cline")
    pt["mean"] = pt.mean(axis=1)
    out[len(out):] = ["", f"Partial τ given {C.BASELINE} (information beyond line coverage), mean over subjects, top 10:", "",
            md(pt["mean"].sort_values(ascending=False).head(10).reset_index())]


def effects():
    tau = read("tau_all.csv")
    if tau is None:
        return
    main = tau[tau["gt"] == C.MAIN_GT]
    h("6. Effect of the number of MRs m (k = 100; Figure 2)")
    ms_of = main.groupby("subject")["m"].max()
    k100 = main[main["k"] == C.MAIN_K].assign(Ms=lambda d: d["subject"].map(ms_of))
    f2 = k100.groupby(["Ms", "metric", "m"])["tau"].mean().unstack("m")
    out.append("Mean τ over seeds and over subjects with the same Ms (Ms = 3: 8 subjects; Ms = 6: grep, sqlite, duckdb). "
               "Per-subject curves: meta/fig2_tau_vs_m.csv / .pdf.\n")
    out.append(md(f2.reset_index()))
    h("7. Effect of suite size k (m = Ms)")
    ms = main.groupby("subject")["m"].max()
    ks = main[main["m"] == main["subject"].map(ms)].groupby(["metric", "k"])["tau"].mean().unstack("k")
    out.append(md(ks.reset_index()))
    h("8. Sensitivity to the ground truth (k = 100, m = Ms)")
    gtt = tau[(tau["k"] == C.MAIN_K) & (tau["m"] == tau["subject"].map(ms))]
    out.append(md(gtt.groupby(["metric", "gt"])["tau"].mean().unstack("gt").reset_index()))
    h("9. Undefined cells")
    und = main.assign(undef=~np.isfinite(main["tau"])).groupby("subject").agg(
        cells=("tau", "size"), undefined=("undef", "sum"), gt_constant=("gt_constant", "sum"),
        metric_constant=("metric_constant", "sum")).reset_index()
    out.append(md(und))
    always = main.groupby("metric")["tau"].apply(lambda s: (~np.isfinite(s)).all())
    out.append("\nMetrics undefined everywhere: " + (", ".join(f"`{m}`" for m in always[always].index) or "none"))


def size_binary():
    sc, bo = read("size_control.csv"), read("binary_outcome.csv")
    h("10. Size control (m = Ms, k ∈ {25, 50, 100} pooled, seed 42) — mean over subjects")
    if sc is not None:
        out.append(md(sc.drop(columns=["subject", "n"]).groupby("metric").mean(numeric_only=True).reset_index()))
    h("11. Binary outcome — per-fault correlations (Table IV configuration)")
    if bo is not None and len(bo):
        for method in ("point_biserial", "rank_biserial"):
            pt = bo[bo["method"] == method].pivot_table(index="metric", columns="subject", values="mean")
            out.extend([f"**{method}** (mean over usable faults):", "", md(pt.reset_index()), ""])
        nf = bo.groupby("subject")[["n_used", "n_faults"]].max().reset_index()
        out[len(out):] = ["", "Faults used (non-constant detection) / available:", "", md(nf)]
    else:
        out.append("no fault data")


def duplicates():
    h("5b. Duplicate metrics (kept in all tables, column duplicate_of)")
    dm, dp = read("duplicate_map.csv"), read("duplicates.csv")
    if dm is None:
        out.append("duplicate_map.csv missing (run meta_eval.py again)")
        return
    groups = dm.groupby("duplicate_of")["metric"].apply(lambda s: ", ".join(f"`{m}`" for m in sorted(s)))
    out.extend([f"- `{c}` ≡ {ms}" for c, ms in groups.items()] or ["- none"])
    if dp is not None and len(dp[dp["kind"] == "near"]):
        out.extend(["", "Near-duplicates (Spearman ≥ 0.995 on every subject):", "", md(dp[dp["kind"] == "near"])])


def failures():
    h("12. Failures and warnings")
    lines = set()
    for f in (R / "logs").glob("score_*.log"):
        for l in f.read_text(errors="ignore").splitlines():
            if "[warn]" in l or "failed metrics" in l:
                lines.add(f"{f.stem}: {l.strip()}")
    out[len(out):] = [f"- {l}" for l in sorted(lines)] or ["- none"]
    out.append("- Note: a numpy-import Traceback in the score logs comes from an interrupted first launch "
               "(12:33, 7 Dec) whose process wrote into the same log files; it did not affect any chunk.")


def files():
    h("13. Files")
    for p in sorted(META.glob("*")):
        out.append(f"- `meta/{p.name}` ({p.stat().st_size / 1024:.0f} KB)")


def bundle():
    name = R / f"results{C.SUFFIX}_bundle_{time.strftime('%Y%m%d_%H%M')}.tar.gz"
    with tarfile.open(name, "w:gz") as tar:
        for p in [f"SUMMARY{C.SUFFIX}.md", C.META_NAME, "logs", "provenance.txt", "pip_freeze.txt", "manifests.sha256", "suites/_summary.json"]:
            if (R / p).exists():
                tar.add(R / p, arcname=p)
        for f in glob.glob(str(R / "scores" / "*" / "*")):
            tar.add(f, arcname=os.path.relpath(f, R))
    print(f"[summary] bundle: {name} ({name.stat().st_size / 1e6:.1f} MB)")


def main():
    out.append("# Full v1 experiment — summary for the result report")
    for fn in (provenance, dataset, setup, runtime, results, duplicates, effects, size_binary, failures, files):
        section(fn)
    (R / f"SUMMARY{C.SUFFIX}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"[summary] wrote {R / f'SUMMARY{C.SUFFIX}.md'}")
    bundle()


if __name__ == "__main__":
    main()
