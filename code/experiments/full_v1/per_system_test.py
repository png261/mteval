"""Per-system test of delta tau = tau_b(X) - tau_b(C_branch) for the main measures of the paper.

The per-system tests in results/meta/table4_rq1.csv and results_combo cannot reach 0.05 after Holm: B = 1000 gives
p >= 0.002 and Holm multiplies it by 46-122 tests per system. Here B = 10,000 and Holm covers only the main measures
defined on the system (2-4), so the smallest adjusted p is 0.0004-0.0008.

Reads the score files of k = 100, m = M_s (score_metrics.py) under MTEVAL_OUT_DIR; without them it reads the committed
extract results/scores_main_k100.csv.gz (pack_scores.py), so it runs from a clone without the data packages.
Writes results/meta_v3/per_system_test.csv (read by paper_v3.py).

  python per_system_test.py [--jobs 6]                             # from the committed extract
  MTEVAL_OUT_DIR=<dir with scores/> python per_system_test.py      # from a rerun
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import common as C
from mteval.inference import holm_adjusted_pvalues
from mteval.meta_metrics import paired_delta_tau

META = Path(__file__).resolve().parent / "results"
MEASURES = ["MC_line", "BCMD", "A_kMR3_branch", "TSDm"]
BASE, B = "C_branch", 10_000


def scores(subject: str) -> pd.DataFrame:
    d = C.chunk_scores(subject, f"s*_k{C.MAIN_K}_m*.csv.gz", C.MAIN_SCORES)
    d = d[d["m"] == d["m"].max()]
    if len(d) != len(C.SEEDS) * C.N_SUITES:
        raise SystemExit(f"{subject}: {len(d)} suites, expected {len(C.SEEDS) * C.N_SUITES}")
    return d


def test(job: tuple[str, str, int]) -> dict | None:
    subject, measure, seed = job
    g = scores(subject)[[measure, BASE, C.MAIN_GT]].replace([np.inf, -np.inf], np.nan).dropna()
    if g.empty or g.nunique().min() < 2:
        return None  # the measure is undefined or constant on this system
    x, z, y = (g[c].to_numpy(float) for c in (measure, BASE, C.MAIN_GT))
    d, (lo, hi), p = paired_delta_tau(x, z, y, n_boot=B, seed=seed)
    return {"subject": subject, "metric": measure, "n": len(g), "delta_tau": d, "ci_lo": lo, "ci_hi": hi, "p": p}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", type=Path, default=META / "meta_v3" / "per_system_test.csv")
    a = ap.parse_args()
    with ProcessPoolExecutor(a.jobs) as ex:
        jobs = [(s, m, a.seed) for s in C.SUBJECTS for m in MEASURES]
        df = pd.DataFrame([r for r in ex.map(test, jobs) if r])
    df["p_holm"] = df.groupby("subject")["p"].transform(lambda p: holm_adjusted_pvalues(p.to_numpy()))
    df["p_holm_all"] = holm_adjusted_pvalues(df["p"].to_numpy())

    t4 = pd.read_csv(META / "meta" / "table4_rq1.csv").query("k == @C.MAIN_K").set_index(["subject", "metric"])["tau"]
    ref = np.array([t4[(s, m)] - t4[(s, BASE)] for s, m in zip(df["subject"], df["metric"])])
    assert np.allclose(df["delta_tau"], ref, atol=1e-6), "scores do not match the committed table4_rq1.csv"

    df.to_csv(a.out, index=False, float_format="%.6g")
    print(df.round(4).to_string(index=False))
    print(f"{(df['p_holm'] < 0.05).sum()} of {len(df)} significant after Holm within system, "
          f"{(df['p_holm_all'] < 0.05).sum()} after Holm over all tests")


if __name__ == "__main__":
    main()
