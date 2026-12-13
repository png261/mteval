"""Compare a rerun of experiments/full_v1 with the committed results of the paper run.

Joins the two tau_all.csv files on (subject, seed, k, m, gt, metric) for the subjects of the rerun and reports, per
subject, how many values match within the tolerance. Exit 1 if any value differs or a committed row is missing.

    python tools/repro/compare_results.py OUT_DIR [--subjects tcas totinfo] [--tol 1e-9]
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[2]
COMMITTED = HERE / "experiments" / "full_v1" / "results" / "meta" / "tau_all.csv"
KEY = ["subject", "seed", "k", "m", "gt", "metric"]
VALUES = ["tau", "ptau_cline"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out_dir", type=Path, help="MTEVAL_OUT_DIR of the rerun (contains meta/tau_all.csv)")
    ap.add_argument("--subjects", nargs="*", help="default: every subject of the rerun")
    ap.add_argument("--tol", type=float, default=1e-9)
    a = ap.parse_args()
    new = pd.read_csv(a.out_dir / "meta" / "tau_all.csv")
    old = pd.read_csv(COMMITTED)
    subjects = a.subjects or sorted(new["subject"].unique())
    bad = 0
    for s in subjects:
        o, n = old[old.subject == s], new[new.subject == s]
        m = o.merge(n, on=KEY, how="left", suffixes=("_paper", "_rerun"), indicator=True)
        missing = int((m["_merge"] == "left_only").sum())
        diffs = 0
        worst = 0.0
        for v in VALUES:
            p, r = m[f"{v}_paper"].to_numpy(float), m[f"{v}_rerun"].to_numpy(float)
            both_nan = np.isnan(p) & np.isnan(r)
            d = np.where(both_nan, 0.0, np.abs(p - r))
            d = np.where(np.isnan(d), np.inf, d)
            diffs += int((d > a.tol).sum())
            worst = max(worst, float(d.max()) if len(d) else 0.0)
        ok = missing == 0 and diffs == 0
        bad += not ok
        print(f"{s:14s} {len(o):6d} committed values  missing {missing}  differing {diffs}  max |diff| {worst:.2e}  "
              + ("OK" if ok else "DIFFERS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
