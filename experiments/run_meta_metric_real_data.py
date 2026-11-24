#!/usr/bin/env python3
"""
Apply every meta-metric in mteval.meta_analysis to the REAL pre-computed suite data
(experiments/outputs/suite_level_meta_evaluation.json: 13 subjects x 100 suites x 12 metrics)
and report which meta-metrics behave sensibly.

Checks (no ground truth exists here, so we use internal consistency):
  1. sanity       - C_random is a junk baseline: does the meta-metric rank it near the bottom?
  2. size trap    - how strongly does suite size alone predict faults on each subject?
  3. agreement    - do meta-metrics induce the same ranking of the 12 adequacy metrics?
  4. resolution   - how many distinct fault values exist (ties make some meta-metrics blind)?
  5. pooled       - cross-subject DerSimonian-Laird pooling for the size-controlled tau.

Reads the paper's JSON but writes only NEW files:
    experiments/outputs/meta_metric_real_data.json / .md
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mteval.meta_analysis.meta_metrics import (  # noqa: E402
    META_METRICS, evaluate_all, kendall_tau, paired_delta_tau, holm_adjusted_pvalues, max_attainable_tau,
)
from mteval.meta_analysis.random_effects import dersimonian_laird_meta_analysis  # noqa: E402

OUT_DIR = ROOT / "experiments" / "outputs"
TARGETS = {"ms": "mutation_score", "fd": "real_defect_score"}


def directed(name, v):
    return v if META_METRICS[name].higher_is_better else -v


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))["subjects"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(OUT_DIR / "suite_level_meta_evaluation.json"))
    ap.add_argument("--out-prefix", default="meta_metric_real_data")
    ap.add_argument("--n-boot", type=int, default=300)
    args = ap.parse_args()

    t0 = time.time()
    subjects = load(Path(args.input))
    adequacy = list(next(iter(subjects.values()))["suites"][0]["metrics"])
    meta_names = list(META_METRICS)

    # res[subject][target][adequacy][meta] = value
    res, info = {}, {}
    for sid, sobj in subjects.items():
        suites = sobj["suites"]
        sizes = np.array([s["size"] for s in suites], float)
        res[sid] = {}
        info[sid] = {"n_suites": len(suites), "n_sizes": int(len(np.unique(sizes)))}
        for tkey, tname in TARGETS.items():
            faults = np.array([s[tname] for s in suites], float)
            info[sid][f"{tkey}_unique_values"] = int(len(np.unique(np.round(faults, 9))))
            info[sid][f"{tkey}_max_tau"] = max_attainable_tau(faults)
            info[sid][f"{tkey}_tau_size_vs_faults"] = kendall_tau(sizes, faults)[0]
            res[sid][tkey] = {
                m: evaluate_all(np.array([s["metrics"][m] for s in suites], float), faults, sizes)
                for m in adequacy
            }

    cases = [(sid, t) for sid in subjects for t in TARGETS]

    # ---- 1. sanity: where does C_random land? ---------------------------------------
    sanity = {}
    for mn in meta_names:
        if not META_METRICS[mn].uses_faults:
            continue
        ranks, beats_stmt = [], []
        for sid, t in cases:
            vals = {m: directed(mn, res[sid][t][m][mn]) for m in adequacy if mn in res[sid][t][m]}
            order = sorted(vals, key=lambda k: -vals[k])  # best first
            ranks.append(order.index("C_random") + 1)
            beats_stmt.append(vals["C_random"] < vals["C_stmt"] - 1e-12)
        sanity[mn] = {"mean_rank_of_C_random": float(np.mean(ranks)),
                      "pct_C_random_in_bottom3": float(np.mean(np.array(ranks) > len(adequacy) - 3)),
                      "pct_C_random_below_C_stmt": float(np.mean(beats_stmt))}

    # ---- 3. agreement between meta-metrics ------------------------------------------
    usable = [m for m in meta_names if META_METRICS[m].uses_faults]
    agree = np.zeros((len(usable), len(usable)))
    for sid, t in cases:
        rank_vec = {mn: [directed(mn, res[sid][t][m][mn]) for m in adequacy] for mn in usable}
        for i, a in enumerate(usable):
            for j, b in enumerate(usable):
                agree[i, j] += kendall_tau(rank_vec[a], rank_vec[b])[0]
    agree /= len(cases)

    # ---- 4/5. pooled per-adequacy-metric view (raw vs size-controlled) --------------
    pooled = {}
    for mn in ("kendall_tau", "partial_kendall", "fixed_size_kendall"):
        pooled[mn] = {}
        for t in TARGETS:
            row = {}
            for m in adequacy:
                rs = [res[sid][t][m][mn] for sid in subjects]
                ns = [info[sid]["n_suites"] for sid in subjects]
                dl = dersimonian_laird_meta_analysis(rs, ns)
                row[m] = {"pooled": dl["pooled_rho"], "ci": dl["ci_95"], "i2": dl["i_squared"]}
            pooled[mn][t] = row

    # ---- real-defect target restricted to subjects whose fault vector can express a correlation
    ok_fd = [sid for sid in subjects if info[sid]["fd_max_tau"] >= 0.5]
    pooled_ok = {}
    for mn in ("kendall_tau", "partial_kendall", "fixed_size_kendall", "incremental_r2"):
        pooled_ok[mn] = {}
        for m in adequacy:
            rs = [res[sid]["fd"][m][mn] for sid in ok_fd]
            ns = [info[sid]["n_suites"] for sid in ok_fd]
            if mn == "incremental_r2":
                pooled_ok[mn][m] = {"pooled": float(np.mean(rs)), "ci": [None, None], "i2": None}
            else:
                dl = dersimonian_laird_meta_analysis(rs, ns)
                pooled_ok[mn][m] = {"pooled": dl["pooled_rho"], "ci": dl["ci_95"], "i2": dl["i_squared"]}

    # ---- delta-tau vs C_stmt with Holm over the 11 other metrics (pooled over subjects, ms) --
    delta = {}
    for sid, sobj in subjects.items():
        suites = sobj["suites"]
        faults = np.array([s["real_defect_score"] for s in suites], float)
        base = np.array([s["metrics"]["C_stmt"] for s in suites], float)
        raw = {}
        for m in adequacy:
            if m == "C_stmt":
                continue
            sc = np.array([s["metrics"][m] for s in suites], float)
            raw[m] = paired_delta_tau(sc, base, faults, n_boot=args.n_boot)
        adj = holm_adjusted_pvalues([v[2] for v in raw.values()])
        delta[sid] = {m: {"delta_tau": v[0], "ci": v[1], "p": v[2], "p_holm": a}
                      for (m, v), a in zip(raw.items(), adj)}

    out = {"adequacy_metrics": adequacy, "meta_metrics": meta_names, "info": info,
           "sanity_C_random": sanity, "agreement_meta_names": usable, "agreement": agree.tolist(),
           "pooled": pooled, "pooled_real_defect_well_resolved": {"subjects": ok_fd, "values": pooled_ok}, "delta_tau_vs_C_stmt_fd": delta, "raw": res}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / f"{args.out_prefix}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

    # ------------------------------------------------------------------- markdown
    L = ["# Meta-metrics on the real suite-level data", "",
         f"Source: `{Path(args.input).name}` ({len(subjects)} subjects, "
         f"{sum(i['n_suites'] for i in info.values())} suites, {len(adequacy)} adequacy metrics). "
         "Generated by `experiments/run_meta_metric_real_data.py`.", "",
         "## 1. Data caveats (read first)", "",
         "| subject | suites | distinct sizes | distinct real-defect values | max attainable tau (real-defect) | max attainable tau (mutation) | tau(size, real-defect) | tau(size, mutation) |",
         "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for sid, i in info.items():
        L.append(f"| {sid} | {i['n_suites']} | {i['n_sizes']} | {i['fd_unique_values']} | "
                 f"{i['fd_max_tau']:.2f} | {i['ms_max_tau']:.2f} | "
                 f"{i['fd_tau_size_vs_faults']:+.2f} | {i['ms_tau_size_vs_faults']:+.2f} |")
    L += ["", "## 2. Sanity check: does the meta-metric push the junk baseline `C_random` down?", "",
          f"Over {len(cases)} (subject x target) cases, ranking {len(adequacy)} adequacy metrics. "
          "Want: mean rank high (bottom = 12), `bottom3` high, `below C_stmt` high.", "",
          "| meta-metric | mean rank of C_random | % in bottom 3 | % below C_stmt |", "|---|---:|---:|---:|"]
    for mn, s in sorted(sanity.items(), key=lambda kv: -kv[1]["mean_rank_of_C_random"]):
        L.append(f"| {mn} | {s['mean_rank_of_C_random']:.1f} | {100*s['pct_C_random_in_bottom3']:.0f}% | "
                 f"{100*s['pct_C_random_below_C_stmt']:.0f}% |")

    L += ["", "## 3. Agreement between meta-metrics", "",
          "Mean Kendall tau between the rankings of the 12 adequacy metrics induced by two "
          "meta-metrics (1 = always same ordering). Low rows = that meta-metric disagrees with the rest.", "",
          "| meta-metric | mean agreement with others | agreement with partial_kendall | agreement with kendall_tau |",
          "|---|---:|---:|---:|"]
    ip, ik = usable.index("partial_kendall"), usable.index("kendall_tau")
    for i, a in enumerate(usable):
        others = [agree[i, j] for j in range(len(usable)) if j != i]
        L.append(f"| {a} | {np.mean(others):.2f} | {agree[i, ip]:.2f} | {agree[i, ik]:.2f} |")

    L += ["", "## 4. Pooled tau per adequacy metric (DerSimonian-Laird over 13 subjects, target = real defects)", "",
          "| adequacy metric | raw Kendall tau | size-controlled (partial) | fixed-size | I2 (partial) |",
          "|---|---:|---:|---:|---:|"]
    for m in sorted(adequacy, key=lambda m: -pooled["partial_kendall"]["fd"][m]["pooled"]):
        L.append(f"| {m} | {pooled['kendall_tau']['fd'][m]['pooled']:+.3f} | "
                 f"{pooled['partial_kendall']['fd'][m]['pooled']:+.3f} | "
                 f"{pooled['fixed_size_kendall']['fd'][m]['pooled']:+.3f} | "
                 f"{pooled['partial_kendall']['fd'][m]['i2']:.0f}% |")

    L += ["", "## 4b. Same, target = mutation score (all 13 subjects; fault vector is well resolved)", "",
          "| adequacy metric | raw Kendall tau | size-controlled (partial) | fixed-size | I2 (partial) |",
          "|---|---:|---:|---:|---:|"]
    for m in sorted(adequacy, key=lambda m: -pooled["partial_kendall"]["ms"][m]["pooled"]):
        L.append(f"| {m} | {pooled['kendall_tau']['ms'][m]['pooled']:+.3f} | "
                 f"{pooled['partial_kendall']['ms'][m]['pooled']:+.3f} | "
                 f"{pooled['fixed_size_kendall']['ms'][m]['pooled']:+.3f} | "
                 f"{pooled['partial_kendall']['ms'][m]['i2']:.0f}% |")

    L += ["", f"## 4c. Target = real defects, only subjects whose max attainable tau >= 0.5 ({len(ok_fd)} of {len(subjects)}: {', '.join(ok_fd)})", "",
          "| adequacy metric | raw Kendall tau | size-controlled (partial) | fixed-size | mean incremental R2 |",
          "|---|---:|---:|---:|---:|"]
    for m in sorted(adequacy, key=lambda m: -pooled_ok["partial_kendall"][m]["pooled"]):
        L.append(f"| {m} | {pooled_ok['kendall_tau'][m]['pooled']:+.3f} | "
                 f"{pooled_ok['partial_kendall'][m]['pooled']:+.3f} | "
                 f"{pooled_ok['fixed_size_kendall'][m]['pooled']:+.3f} | "
                 f"{pooled_ok['incremental_r2'][m]['pooled']:.3f} |")

    L += ["", "## 5. Delta-tau vs C_stmt on real defects (Holm-adjusted p < 0.05 counted over 13 subjects)", "",
          "| adequacy metric | subjects significantly better | subjects significantly worse | mean delta-tau |",
          "|---|---:|---:|---:|"]
    for m in adequacy:
        if m == "C_stmt":
            continue
        better = sum(1 for s in delta.values() if s[m]["p_holm"] < 0.05 and s[m]["delta_tau"] > 0)
        worse = sum(1 for s in delta.values() if s[m]["p_holm"] < 0.05 and s[m]["delta_tau"] < 0)
        L.append(f"| {m} | {better} | {worse} | {np.mean([s[m]['delta_tau'] for s in delta.values()]):+.3f} |")
    md = "\n".join(L) + "\n"
    (OUT_DIR / f"{args.out_prefix}.md").write_text(md, encoding="utf-8")
    print(md)
    print(f"[done] {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
