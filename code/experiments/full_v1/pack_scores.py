"""Pack the score chunks that the tests on single systems and the pooling analysis read into two small committed files.

  main     results/scores_main_k100.csv.gz         k = 100, m = M_s: 300 suites per subject (per_system_test.py, review3_checks.py)
  pooling  results_combo/scores_pooling_m1.csv.gz  combination run, k = 100, m = 1: 150 suites per MR (pooling_m1.py)

Rows keep the order of the chunk files (sorted by file name), which the paired bootstrap of per_system_test.py depends on.

  MTEVAL_OUT_DIR=<dir with scores/ of the main run>         python pack_scores.py main
  MTEVAL_OUT_DIR=<dir with scores/ of the combination run>  python pack_scores.py pooling
"""
from __future__ import annotations

import argparse

import pandas as pd

import common as C

KEYS = ["subject", "seed", "k", "m", "suite_id", "mrs"]
MEASURES = {"main": ["C_branch", "C_line", "MC_line", "BCMD", "A_kMR3_branch", "TSDm"],
            "pooling": ["C_branch", "C_line", "MC_line", "BCMD", "TSDm"]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["main", "pooling"])
    a = ap.parse_args()
    parts = []
    for s in C.SUBJECTS:
        files = sorted(f for f in C.scores_dir(s).glob(f"s*_k{C.MAIN_K}_m*.csv.gz") if ".tmp." not in f.name)
        d = pd.concat([pd.read_csv(f) for f in files])
        d = d[d["m"] == (d["m"].max() if a.what == "main" else 1)]
        want = len(C.SEEDS) * C.N_SUITES if a.what == "main" else 150 * d["mrs"].nunique()
        if len(d) != want:
            raise SystemExit(f"{s}: {len(d)} suites, expected {want}")
        parts.append(d[KEYS + C.GROUND_TRUTHS + [m for m in MEASURES[a.what] if m in d]])
    out = C.MAIN_SCORES if a.what == "main" else C.POOLING_SCORES
    df = pd.concat(parts)
    df.to_csv(out, index=False)
    print(f"{out}: {len(df)} rows, {out.stat().st_size / 1024:.0f} kB")


if __name__ == "__main__":
    main()
