#!/usr/bin/env python3
"""
Person 2 report: MT-aware mutation results, MR diversity (MUT model) and MR fault detection
rates for one or more MTEval subjects.

Usage:
    python experiments/run_mutation_fault_detection_report.py <subject_id_or_path> [...] \
        [--suites 100] [--suite-size 50] [--seed 0] [--out experiments/outputs]

Writes <out>/mutation_fault_detection_<subject>.json containing:
  - killed / survived mutant summary and per-mutant report (whole pair pool)
  - per-MR fault detection rates
  - MR diversity matrix (MUT model)
  - MS_mt, MS_mt_crash, MS_mt_rel, MS_mt_min, MR_div, MR_FDR, FDR_pair on random suites
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mteval.core.subject import Subject  # noqa: E402
from mteval.metrics import (  # noqa: E402
    get_metric,
    mutant_kill_report,
    mr_diversity_scores,
    mr_fault_detection_rates,
)

METRICS = ["MS_mt", "MS_mt_crash", "MS_mt_rel", "MS_mt_min", "MR_div", "MR_FDR", "FDR_pair"]


def build_report(subject: Subject, n_suites: int, suite_size: int, seed: int) -> dict:
    tel = subject.telemetry
    if "kill_matrix" not in tel:
        raise SystemExit(f"Subject '{subject.subject_id}' has no mutant kill data.")
    n_pool = tel["kill_matrix"].shape[1]

    kills = mutant_kill_report(tel)
    status = {}
    for k in kills:
        status[k["status"]] = status.get(k["status"], 0) + 1

    rng = np.random.default_rng(seed)
    size = min(suite_size, n_pool)
    suites = [rng.choice(n_pool, size, replace=False) for _ in range(n_suites)]
    scores = {m: [get_metric(m).compute(s, tel) for s in suites] for m in METRICS}

    return {
        "subject": subject.subject_id,
        "n_pairs": int(n_pool),
        "n_mutants": len(kills),
        "mutant_status_counts": status,
        "has_mr_labels": "mr_ids" in tel,
        "mr_fault_detection_rates": mr_fault_detection_rates(tel),
        "mr_diversity": mr_diversity_scores(tel),
        "suite_metrics": {
            "n_suites": n_suites,
            "suite_size": size,
            "seed": seed,
            "summary": {m: {"mean": float(np.mean(v)), "std": float(np.std(v))} for m, v in scores.items()},
        },
        "mutants": kills,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("subjects", nargs="+")
    ap.add_argument("--suites", type=int, default=100)
    ap.add_argument("--suite-size", type=int, default=50)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "outputs")
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    for sid in args.subjects:
        report = build_report(Subject(sid), args.suites, args.suite_size, args.seed)
        out = args.out / f"mutation_fault_detection_{report['subject']}.json"
        with open(out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print(f"[+] {report['subject']}: {report['mutant_status_counts']} -> {out}")


if __name__ == "__main__":
    main()
