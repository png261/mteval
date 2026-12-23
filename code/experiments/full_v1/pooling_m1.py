"""RQ2, pooling of MR combinations: pooled and within-combination tau_b on the same suites (m = 1, k = 100).

Both sides use the combination suites (make_suites_combo.py --n-combo 50: 150 suites per MR). Before 20/12 the pooled
side came from the main run (results/meta/fig2_tau_vs_m.csv), that is, from other suites. The suites of an MR whose kills
the ground truth leaves out (Z3: SAE) are dropped from both sides: their MS is 0 by definition.

Reads the score files of the combination run under MTEVAL_OUT_DIR; without them it reads the committed extract
results_combo/scores_pooling_m1.csv.gz (pack_scores.py), so it runs from a clone without the data packages.
Writes results_combo/meta/pooling_m1.csv (read by paper_v3.py).

  python pooling_m1.py                                    # from the committed extract
  MTEVAL_OUT_DIR=<dir with scores/> python pooling_m1.py  # from a rerun
"""
from pathlib import Path

import numpy as np
import pandas as pd

import common as C
from meta_eval import finite, tau
from mteval.core.subject import GROUND_TRUTH_EXCLUDED_MRS

OUT = Path(__file__).resolve().parent / "results_combo" / "meta"
MEASURES = ["MC_line", "BCMD", "TSDm", "C_branch", "C_line"]

rows = []
for s in C.SUBJECTS:
    d = C.chunk_scores(s, f"s*_k{C.MAIN_K}_m1.csv.gz", C.POOLING_SCORES)
    if d.groupby("mrs").size().ne(150).any() or d["seed"].nunique() != len(C.SEEDS):
        raise SystemExit(f"{s}: expected 150 suites per MR over {len(C.SEEDS)} seeds")
    d = d[~d["mrs"].isin(GROUND_TRUTH_EXCLUDED_MRS.get(s, ()))]

    def tb(g: pd.DataFrame, m: str) -> float:
        g = finite(g, [C.MAIN_GT, m])
        return tau(g[m].to_numpy(float), g[C.MAIN_GT].to_numpy(float))

    for m in MEASURES:
        per = {mr: tb(g, m) for mr, g in d.groupby("mrs")}
        rows += [{"subject": s, "metric": m, "part": mr, "tau": t} for mr, t in per.items()]
        rows.append({"subject": s, "metric": m, "part": "within (median)", "tau": pd.Series(per).median()})
        rows.append({"subject": s, "metric": m, "part": "pooled", "tau": tb(d, m) if np.isfinite(list(per.values())).any() else np.nan})
df = pd.DataFrame(rows)

ref = pd.read_csv(OUT / "fig2_combo_combo.csv").query("m == 1 and part == 'pooled'").set_index(["subject", "metric", "combo"])["tau"]
per = df[~df["part"].isin(["within (median)", "pooled"])]
assert np.allclose(per["tau"], [ref[(r.subject, r.metric, r.part)] for r in per.itertuples()], atol=1e-6, equal_nan=True), \
    "scores do not match the committed fig2_combo_combo.csv"
df.to_csv(OUT / "pooling_m1.csv", index=False, float_format="%.6g")
w = df.pivot_table(index=["subject", "metric"], columns="part", values="tau")[["pooled", "within (median)"]]
print(w.assign(change=w["pooled"] - w["within (median)"]).round(3).to_string())
