"""
MR fault detection rate / effectiveness measured with mutants.

Two standard views of MR effectiveness in the MT literature:
  - Fault-detection effectiveness of an MR: number of (valid) mutants it kills OR crashes,
    Liu, Kuo, Towey, Chen. "How Effectively Does Metamorphic Testing Alleviate the Oracle
    Problem?". TSE 40(1), 2014 ("Both crashing and killing implied the detection of faults",
    Sec. V-B). Here it is divided by |M| to give a rate in [0, 1].
  - Failure-revealing rate of the MR's test cases: fraction of its test cases that reveal
    a given fault, the per-test-case effectiveness used by Chen et al. (JIISIC 2004) and
    Asrafi, Liu, Kuo (SSIRI 2011) when comparing MRs.

Mutants act as the faulty versions. MR_FDR follows Liu et al. and counts crashes /
timeouts (``crash_matrix``) as detections; MR_FDR_mr counts MR violations only.
"""
from typing import Any, Dict, Optional

import numpy as np

from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.metrics.mutation import detection_matrix, valid_mask


def mr_fault_detection_rates(
    telemetry: Dict[str, Any],
    suite_indices: Optional[np.ndarray] = None,
    include_crashes: bool = False,
) -> Dict[str, Dict[str, float]]:
    """
    Per-MR effectiveness report over the given pairs (default: whole pool).

    For MR r with pairs P_r and valid mutants M:
      fdr          = |{m ∈ M : ∃ t ∈ P_r kills m}| / |M|
      revealing_rate = mean_{m ∈ M killed by r} |{t ∈ P_r kills m}| / |P_r|
    """
    det = detection_matrix(telemetry, include_crashes)
    mr_ids = telemetry.get("mr_ids")
    if det is None or mr_ids is None:
        return {}
    mr_ids = np.asarray(mr_ids)
    suite = np.arange(det.shape[1]) if suite_indices is None else np.asarray(suite_indices, dtype=int)
    det = det[valid_mask(telemetry, det.shape[0])]
    n_valid = det.shape[0]
    report = {}
    for r in sorted(set(mr_ids[suite].tolist())):
        pairs = suite[mr_ids[suite] == r]
        sub = det[:, pairs]
        killed = sub.any(axis=1)
        per_mut_rate = sub.mean(axis=1)
        report[str(r)] = {
            "n_pairs": int(len(pairs)),
            "n_killed_mutants": int(killed.sum()),
            "n_valid_mutants": int(n_valid),
            "fdr": float(killed.sum() / n_valid) if n_valid else 0.0,
            "revealing_rate": float(per_mut_rate[killed].mean()) if killed.any() else 0.0,
        }
    return report


@register_metric("MR_FDR", category="fault_detection")
class MRFaultDetectionRate(BaseAdequacyMetric):
    """
    Mean per-MR fault detection rate over the MRs used by the suite (each MR judged only on
    its own pairs in the suite). A mutant counts as detected when it is killed or crashed,
    as in Liu et al. (TSE 2014). Unlike MS_mt, which unions all pairs, this rewards suites
    whose individual MRs are each effective.
    """

    include_crashes = True

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        rates = mr_fault_detection_rates(telemetry, suite_indices, self.include_crashes)
        if not rates:
            return 0.0
        return float(np.mean([v["fdr"] for v in rates.values()]))


@register_metric("MR_FDR_mr", category="fault_detection")
class MRFaultDetectionRateViolationsOnly(MRFaultDetectionRate):
    """MR_FDR counting MR violations only (crashes / timeouts ignored)."""

    include_crashes = False


@register_metric("FDR_pair", category="fault_detection")
class PairFaultDetectionRate(BaseAdequacyMetric):
    """
    Pair-level fault detection rate: fraction of (pair, valid mutant) combinations in which
    the pair reveals the mutant, i.e. the expected share of mutants a randomly chosen pair
    of the suite detects.

        FDR_pair(T) = (1 / (|T| · |M|)) · Σ_{t ∈ T} |{m ∈ M : t kills m}|
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        det = detection_matrix(telemetry)
        suite = np.asarray(suite_indices, dtype=int)
        if det is None or len(suite) == 0:
            return 0.0
        det = det[valid_mask(telemetry, det.shape[0])]
        if det.shape[0] == 0:
            return 0.0
        return float(det[:, suite].mean())
