"""Combo run, step 3: Figure 2 by MR combination + significance over m (outline V-B).

For every subject, m and MR combination: tau_b(metric, MAIN_GT) over the suites of that combination
(3 seeds pooled). Per (subject, m, metric): median, Q1, Q3 over combinations (outline: "trung vị kèm
khoảng tứ phân vị qua các tổ hợp"; m = Ms has one combination, so its Q1/Q3 are over seeds instead).
Delta-tau vs C_line per (subject, m) on all suites of that m (paired bootstrap), Holm within each subject
over all (m, metric) tests (outline V-B, Lưu ý).

Sources:
  --source combo  results_combo/scores (m < Ms, N_COMBO suites per combination) + main run m = Ms
  --source main   main run only (k = MAIN_K, combinations rotated inside 100 suites: few suites each)
Output: results_combo/meta/fig2_combo_<source>.csv, fig2_combo_<source>_summary.csv, fig2_delta_<source>.csv

  python meta_combo.py --source combo --jobs 8
"""

from __future__ import annotations

import argparse
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import common as C
from meta_eval import defined, finite, tau
from mteval.inference import holm_adjusted_pvalues
from mteval.meta_metrics import paired_delta_tau

HERE = Path(__file__).resolve().parent
MAIN = HERE / "results"
MIN_SUITES = 5                       # below this a combination's tau is not computed


def load(dirpath: Path, k: int, m_filter=None):
    files = sorted(p for p in dirpath.glob(f"s*_k{k}_m*.csv.gz") if ".tmp." not in p.name)
    frames = [pd.read_csv(f) for f in files]
    if not frames:
        return None
    df = pd.concat(frames, ignore_index=True)
    return df if m_filter is None else df[m_filter(df)]


def analyse(args):
    name, source = args
    warnings.filterwarnings("ignore")
    main = load(MAIN / "scores" / name, C.MAIN_K)
    if main is None:
        return name, None
    ms = int(main["m"].max())
    if source == "combo":
        extra = load(C.OUT_DIR / "scores" / name, C.MAIN_K)
        if extra is None:
            return name, None
        df = pd.concat([extra[extra["m"] < ms], main[main["m"] == ms]], ignore_index=True)
    else:
        df = main
    metrics = [c for c in df.columns if c not in ("subject", "seed", "k", "m", "suite_id", "mrs")
               and c not in C.GROUND_TRUTHS]

    rows = []
    for (m, combo), g in df.groupby(["m", "mrs"]):
        groups = [("pooled", g)] + ([(f"seed{s}", gs) for s, gs in g.groupby("seed")] if m == ms else [])
        for label, gg in groups:
            for met in metrics:
                g2 = finite(gg, [C.MAIN_GT, met])
                t = tau(g2[met].to_numpy(float), g2[C.MAIN_GT].to_numpy(float)) if len(g2) >= MIN_SUITES else np.nan
                rows.append({"subject": name, "Ms": ms, "m": m, "combo": combo, "part": label, "metric": met,
                             "n": len(g2), "tau": t})
    per_combo = pd.DataFrame(rows)

    summ = []
    for (m, met), g in per_combo.groupby(["m", "metric"]):
        part = g[g["part"] != "pooled"] if m == ms else g[g["part"] == "pooled"]   # m = Ms: spread over seeds
        v = part["tau"].to_numpy(float)
        v = v[np.isfinite(v)]
        summ.append({"subject": name, "Ms": ms, "m": m, "metric": met, "n_combos": int((g["part"] == "pooled").sum()),
                     "n_defined": len(v), "median": np.median(v) if len(v) else np.nan,
                     "q1": np.percentile(v, 25) if len(v) else np.nan, "q3": np.percentile(v, 75) if len(v) else np.nan,
                     "suites_per_combo": float(g.loc[g["part"] == "pooled", "n"].mean())})
    summary = pd.DataFrame(summ)

    drows = []
    for m, g in df.groupby("m"):
        for met in metrics:
            if met == C.BASELINE:
                continue
            g3 = finite(g, [met, C.MAIN_GT, C.BASELINE])
            x, y, z = (g3[c].to_numpy(float) for c in (met, C.MAIN_GT, C.BASELINE))
            r = {"subject": name, "Ms": ms, "m": m, "metric": met, "n": len(g3),
                 "delta_tau": np.nan, "ci_lo": np.nan, "ci_hi": np.nan, "p": np.nan}
            if defined(x, y) and defined(z):
                d, (lo, hi), p = paired_delta_tau(x, z, y, n_boot=C.N_BOOT, seed=2026)
                r.update(delta_tau=d, ci_lo=lo, ci_hi=hi, p=p)
            drows.append(r)
    delta = pd.DataFrame(drows)
    ok = np.isfinite(delta["p"].to_numpy(float))
    delta["p_holm"] = np.nan
    if ok.any():
        delta.loc[ok, "p_holm"] = holm_adjusted_pvalues(delta.loc[ok, "p"].to_numpy(float))
    return name, (per_combo, summary, delta)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["combo", "main"], default="combo")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--subjects", nargs="*", default=C.SUBJECTS)
    a = ap.parse_args()
    out = C.OUT_DIR / C.META_NAME
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    with ProcessPoolExecutor(max_workers=a.jobs) as ex:
        for name, r in ex.map(analyse, [(s, a.source) for s in a.subjects]):
            if r is None:
                print(f"[meta-combo] {name}: no scores, skipped", flush=True)
            else:
                res[name] = r
                print(f"[meta-combo] {name}: done", flush=True)
    if not res:
        raise SystemExit("no subject analysed")
    for i, stem in enumerate(["fig2_combo", "fig2_combo_summary", "fig2_delta"]):
        pd.concat([r[i] for r in res.values()], ignore_index=True).to_csv(out / f"{stem}_{a.source}.csv", index=False)
    print(f"[meta-combo] wrote {out}/fig2_*_{a.source}.csv", flush=True)


if __name__ == "__main__":
    main()
