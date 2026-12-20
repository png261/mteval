"""Step 2: score every suite of one subject with every adequacy metric and every ground truth.

Writes one chunk per (seed, k, m) so an interrupted run resumes where it stopped:
  results/scores/<subject>/s<seed>_k<k>_m<m>.csv.gz   one row per suite: keys + ground truths + metrics
  results/scores/<subject>/s<seed>_k<k>_m<m>.faults.npz   bool (n_suites, n_faults) per-fault detection
  results/scores/<subject>/timing.json                seconds per metric (to spot slow metrics)

Adequacy metrics = every registered metric except those that read the kill matrix
(categories 'mutation' and 'fault_detection': they are ground truth, not adequacy).
Aliases are scored once (C_line, not C_stmt). Kill matrices are restricted to valid pairs.

  python score_metrics.py --subject tcas
  python score_metrics.py --subject tcas --only C_line MTcov_suite   # quick check of a few metrics
"""

from __future__ import annotations

import argparse
import json
import time
import warnings
from collections import defaultdict

import numpy as np
import pandas as pd

import common as C
from mteval.core.subject import Subject
from mteval.metrics import METRIC_REGISTRY
from mteval.metrics.fault._mutation import drop_excluded_pairs
from mteval.meta_metrics import suite_fault_matrix

EXCLUDED_CATEGORIES = {"mutation", "fault_detection"}
PREFERRED = {"C_line", "MC_line", "C_hit_diff", "C_common", "C_gain", "C_random"}


def adequacy_metric_names():
    by_cls = defaultdict(list)
    for name, cls in METRIC_REGISTRY.items():
        if cls.category not in EXCLUDED_CATEGORIES:
            by_cls[cls].append(name)
    names = []
    for aliases in by_cls.values():
        pref = [a for a in aliases if a in PREFERRED]
        names.append(pref[0] if pref else min(aliases))
    return sorted(names)


def masked_telemetry(subject: Subject, valid: np.ndarray) -> dict:
    """Shallow copy of the telemetry with kills/crashes removed on invalid pairs and on the pairs the ground truth
    leaves out (Z3: SAE). Their coverage stays, so they still score the measures."""
    tel = dict(subject.telemetry)
    tel.pop("_mteval_cache", None)
    for key in ("kill_matrix", "kill_matrix_strict", "crash_matrix"):
        if tel.get(key) is not None:
            arr = np.asarray(tel[key], dtype=bool)
            tel[key] = drop_excluded_pairs(arr & valid[None, : arr.shape[1]], tel)
    return tel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", required=True)
    ap.add_argument("--only", nargs="*", help="score only these metrics (debugging)")
    a = ap.parse_args()
    warnings.filterwarnings("ignore")

    name = a.subject
    t0 = time.time()
    subject = Subject(str(C.subject_dir(name)))
    _, _, valid = C.load_pairs(name)
    tel = masked_telemetry(subject, valid)
    n_pairs = len(valid)
    fault_ids, fault_detect = C.load_faults(name, n_pairs, valid)
    metrics = a.only or adequacy_metric_names()
    gts = {g: METRIC_REGISTRY[g]() for g in C.GROUND_TRUTHS}
    insts = {m: METRIC_REGISTRY[m]() for m in metrics}
    print(f"[score] {name}: {n_pairs} pairs ({int(valid.sum())} valid), {len(metrics)} metrics, "
          f"{len(fault_ids)} faults, load {time.time() - t0:.1f}s", flush=True)

    out = C.scores_dir(name)
    out.mkdir(parents=True, exist_ok=True)
    json.dump({"metrics": metrics, "ground_truths": C.GROUND_TRUTHS, "fault_ids": fault_ids},
              open(out / "columns.json", "w"), indent=1)
    timing_file = out / "timing.json"
    timing = defaultdict(float, json.load(open(timing_file)) if timing_file.exists() else {})
    failed = set()

    suites = pd.read_json(C.suites_path(name), lines=True)
    for (seed, k, m), grp in suites.groupby(["seed", "k", "m"], sort=True):
        chunk = out / f"s{seed}_k{k}_m{m}.csv.gz"
        if chunk.exists():
            continue
        tel["random_seed"] = int(seed)
        tc = time.time()
        rows = []
        for _, r in grp.iterrows():
            idx = np.asarray(r["idx"], dtype=np.intp)
            row = {"subject": name, "seed": seed, "k": k, "m": m, "suite_id": r["suite_id"],
                   "mrs": "+".join(r["mrs"])}
            for g, inst in gts.items():
                row[g] = inst.compute(idx, tel)
            for mname, inst in insts.items():
                ts = time.time()
                try:
                    row[mname] = float(inst.compute(idx, tel))
                except Exception as e:  # a broken metric must not stop the run
                    row[mname] = float("nan")
                    if mname not in failed:
                        failed.add(mname)
                        print(f"[warn] {name}: {mname} failed: {type(e).__name__}: {e}", flush=True)
                timing[mname] += time.time() - ts
            rows.append(row)
        det = suite_fault_matrix(fault_detect, [np.asarray(x, dtype=np.intp) for x in grp["idx"]]) \
            if len(fault_ids) else np.zeros((len(grp), 0), dtype=bool)
        np.savez_compressed(out / f"s{seed}_k{k}_m{m}.faults.npz", detect=det)
        tmp = out / f"s{seed}_k{k}_m{m}.tmp.csv.gz"
        pd.DataFrame(rows).to_csv(tmp, index=False)
        tmp.rename(chunk)                       # atomic: a chunk file is either complete or absent
        json.dump(dict(sorted(timing.items(), key=lambda kv: -kv[1])), open(timing_file, "w"), indent=1)
        print(f"[score] {name} seed={seed} k={k} m={m}: {len(grp)} suites in {time.time() - tc:.1f}s", flush=True)

    print(f"[score] {name} done in {(time.time() - t0) / 60:.1f} min; failed metrics: {sorted(failed) or 'none'}",
          flush=True)


if __name__ == "__main__":
    main()
