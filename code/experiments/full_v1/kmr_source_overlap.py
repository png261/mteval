"""How many source inputs of a test suite occur with two or three MRs (review of the third submission, 23/12/2026).

k-MR with q = 3 gives a source input the weight min(|MRs of the input in the suite| / 3, 1). make_suites.py draws the pairs of each
MR independently, so an input reaches weight 1 only when the draws of three MRs happen to hit it. This script counts, for the
suites of the main analysis (k = 100, m = M_s, 3 seeds x 100 suites), the source inputs with >= 2 and >= 3 MRs in each suite,
and the same counts in the whole pool of valid pairs.

Needs pairs.json / clean.json of each package and the suite files (make_suites.py), which are not committed.
Writes results/meta_v3/kmr_source_overlap.csv.

  MTEVAL_DATA_DIR=<packages> MTEVAL_OUT_DIR=<dir with suites/> python kmr_source_overlap.py
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

import common as C

OUT = Path(__file__).resolve().parent / "results" / "meta_v3" / "kmr_source_overlap.csv"
SOURCE_KEYS = ("source_id", "src_test")  # as mteval.core.subject


def source_ids(pairs: list[dict]) -> np.ndarray | None:
    for key in SOURCE_KEYS:
        if all(p.get(key) is not None for p in pairs):
            out = np.empty(len(pairs), dtype=object)
            for p in pairs:
                out[int(p["id"])] = str(p[key])
            return out
    return None


def mrs_per_source(idx: np.ndarray, src: np.ndarray, mr: np.ndarray) -> np.ndarray:
    seen = defaultdict(set)
    for i in idx:
        seen[src[i]].add(mr[i])
    return np.array([len(v) for v in seen.values()])


def main() -> None:
    rows = []
    for name in C.SUBJECTS:
        if not (C.subject_dir(name) / "pairs.json").exists() or not C.suites_path(name).exists():
            print(f"[skip] {name}: package or suite file missing")
            continue
        pairs, mr, valid = C.load_pairs(name)
        src = source_ids(pairs)
        if src is None:
            print(f"[skip] {name}: pairs have no source id (k-MR with q >= 2 is undefined)")
            continue
        suites = [json.loads(line) for line in open(C.suites_path(name), encoding="utf-8")]
        ms = max(s["m"] for s in suites)
        main_suites = [s for s in suites if s["k"] == C.MAIN_K and s["m"] == ms]
        if len(main_suites) != len(C.SEEDS) * C.N_SUITES:
            raise SystemExit(f"{name}: {len(main_suites)} suites, expected {len(C.SEEDS) * C.N_SUITES}")
        per = [mrs_per_source(np.asarray(s["idx"]), src, mr) for s in main_suites]
        ge2 = np.array([(c >= 2).sum() for c in per])
        ge3 = np.array([(c >= 3).sum() for c in per])
        n_src = np.array([len(c) for c in per])
        pool = mrs_per_source(np.flatnonzero(valid), src, mr)
        rows.append({"subject": name, "n_mrs": ms, "suites": len(per), "sources_per_suite": n_src.mean(),
                     "ge2_mean": ge2.mean(), "ge2_min": ge2.min(), "ge2_max": ge2.max(),
                     "ge3_mean": ge3.mean(), "ge3_min": ge3.min(), "ge3_max": ge3.max(),
                     "suites_with_ge3": int((ge3 > 0).sum()),
                     "pool_sources": len(pool), "pool_ge2": int((pool >= 2).sum()), "pool_ge3": int((pool >= 3).sum())})
        print(f"[ok] {name}")
    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False, float_format="%.4g")
    print(df.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
