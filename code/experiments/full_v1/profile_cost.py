"""Combo run, step 0: time and memory of every adequacy metric (outline IV-C Đ3, VI-A "cost").

For one subject: takes N_PROFILE suites of the main run (k = MAIN_K, m = Ms, seed 42) and, for every
metric, on a fresh copy of the telemetry (so no metric reuses another's cache):
  cold_s       time of the first suite (includes building any per-subject cache)
  warm_ms      mean time per suite over the remaining suites
  peak_mb      peak Python/numpy allocation during the first suite (tracemalloc, separate pass)
Subject load time and process max RSS are recorded too.

Output: <MTEVAL_OUT_DIR>/cost/<subject>.csv  (MTEVAL_OUT_DIR = results_combo/)
  python profile_cost.py --subject tcas
"""

from __future__ import annotations

import argparse
import json
import resource
import time
import tracemalloc
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

import common as C
from mteval.core.subject import Subject
from mteval.metrics import METRIC_REGISTRY
from score_metrics import adequacy_metric_names, masked_telemetry

N_PROFILE = 20
MAIN_RESULTS = Path(__file__).resolve().parent / "results"     # suites of the main run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", required=True)
    ap.add_argument("--n", type=int, default=N_PROFILE)
    a = ap.parse_args()
    warnings.filterwarnings("ignore")
    name = a.subject

    t0 = time.perf_counter()
    subject = Subject(str(C.subject_dir(name)))
    _, _, valid = C.load_pairs(name)
    load_s = time.perf_counter() - t0

    suites = pd.read_json(MAIN_RESULTS / "suites" / f"{name}.jsonl", lines=True)
    ms = int(suites["m"].max())
    sel = suites[(suites["k"] == C.MAIN_K) & (suites["m"] == ms) & (suites["seed"] == C.FIG2_SEED)].head(a.n)
    idxs = [np.asarray(i, dtype=np.intp) for i in sel["idx"]]

    rows = []
    for mname in adequacy_metric_names():
        inst = METRIC_REGISTRY[mname]()
        r = {"subject": name, "metric": mname, "n_suites": len(idxs), "cold_s": np.nan, "warm_ms": np.nan,
             "peak_mb": np.nan, "error": ""}
        try:
            tel = masked_telemetry(subject, valid)
            tel["random_seed"] = C.FIG2_SEED
            ts = time.perf_counter()
            inst.compute(idxs[0], tel)
            r["cold_s"] = time.perf_counter() - ts
            warm = []
            for idx in idxs[1:]:
                ts = time.perf_counter()
                inst.compute(idx, tel)
                warm.append(time.perf_counter() - ts)
            r["warm_ms"] = 1000 * float(np.mean(warm)) if warm else np.nan
            tel = masked_telemetry(subject, valid)          # memory pass on a fresh cache
            tel["random_seed"] = C.FIG2_SEED
            tracemalloc.start()
            inst.compute(idxs[0], tel)
            r["peak_mb"] = tracemalloc.get_traced_memory()[1] / 2 ** 20
            tracemalloc.stop()
        except Exception as e:                               # report, never stop
            if tracemalloc.is_tracing():
                tracemalloc.stop()
            r["error"] = f"{type(e).__name__}: {e}"[:200]
        rows.append(r)
        print(f"[cost] {name} {mname:16s} cold {r['cold_s']:.3f}s warm {r['warm_ms']:.1f}ms "
              f"peak {r['peak_mb']:.1f}MB {r['error']}", flush=True)

    out = C.OUT_DIR / "cost"
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out / f"{name}.csv", index=False)
    json.dump({"subject": name, "load_s": load_s, "max_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
               "n_suites": len(idxs), "k": C.MAIN_K, "m": ms}, open(out / f"{name}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
