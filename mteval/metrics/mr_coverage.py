"""
MR-aware adequacy criteria: k-MR coverage and MR coverage.

Reference:
  [Fu24] A. Fu, C.-A. Sun, J. Zhang, H. Liu. "Test Adequacy for Metamorphic Testing:
         Criteria, Measurement, and Implication". arXiv:2412.20692, 2024.

Required telemetry (injected by ``Subject`` from pairs.json):
  - ``mr_ids``     : array (N_pairs,) with the MR label of every pair.
  - ``source_ids`` : optional array (N_pairs,) identifying the source input of every pair.
                     Pairs that share a source input must share the same id. When missing,
                     every pair is treated as having its own source input.
  - ``n_mrs``      : optional int, total number of MRs of the subject (denominator of C_mr).
"""
import warnings
from typing import Any, Dict

import numpy as np

from mteval.metrics._arms import get_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric


def _labels(telemetry: Dict[str, Any], key: str, n_pool: int) -> np.ndarray:
    values = telemetry.get(key)
    if values is None:
        return None
    values = np.asarray(values)
    if len(values) != n_pool:
        warnings.warn(f"telemetry['{key}'] has {len(values)} entries but the pool has {n_pool} pairs; ignoring it.")
        return None
    return values


@register_metric("C_kmr", category="metamorphic_sota")
class KMRCoverage(BaseAdequacyMetric):
    """
    k-MR coverage measurement C^k_MT(Cc) [Fu24, Definitions 4-5], with Cc = the coverage
    criterion stored in ``elements`` (line coverage for the MTEval datasets).

    Test requirements E = all instrumented entities. A source input t satisfies r if the
    source execution of t covers r. SRO(t) is the set of distinct MRs used with t in the suite.

        C^k_MT = (1/|E|) * Σ_{r ∈ E} max_{t satisfies r} min(|SRO(t)| / k, 1)

    so an entity counts fully only when some source input covering it is checked by at
    least k different MRs, and partially otherwise. With k = 1 the measure reduces to the
    plain source-input coverage of Cc.
    """

    def __init__(self, k: int = 2):
        if k < 1:
            raise ValueError("k must be >= 1")
        self.k = int(k)

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        arms = get_arms(suite_indices, telemetry)
        if arms is None:
            return 0.0
        src_cov = arms[0]
        n_entities = src_cov.shape[1]
        if n_entities == 0:
            return 0.0
        suite_indices = np.asarray(suite_indices, dtype=int)
        n_pool = len(telemetry["elements"])

        mr_ids = _labels(telemetry, "mr_ids", n_pool)
        if mr_ids is None:
            warnings.warn("C_kmr: telemetry has no 'mr_ids'; treating all pairs as one MR.")
            mr_ids = np.zeros(n_pool, dtype=int)
        source_ids = _labels(telemetry, "source_ids", n_pool)
        if source_ids is None:
            source_ids = np.arange(n_pool)

        sel_src = source_ids[suite_indices]
        sel_mr = mr_ids[suite_indices]
        _, group = np.unique(sel_src, return_inverse=True)

        # Coverage of each distinct source input and the weight min(|SRO(t)|/k, 1).
        order = np.argsort(group, kind="stable")
        sorted_group = group[order]
        starts = np.flatnonzero(np.r_[True, sorted_group[1:] != sorted_group[:-1]])
        group_cov = np.logical_or.reduceat(src_cov[order], starts, axis=0)
        bounds = np.r_[starts, len(order)]
        weights = np.array([
            min(len(set(sel_mr[order[bounds[g]:bounds[g + 1]]].tolist())) / self.k, 1.0)
            for g in range(len(starts))
        ])

        # Each entity takes the best weight among the source inputs that cover it.
        score = 0.0
        assigned = np.zeros(n_entities, dtype=bool)
        for w in np.unique(weights)[::-1]:
            newly = np.any(group_cov[weights == w], axis=0) & ~assigned
            score += w * np.count_nonzero(newly)
            assigned |= newly
        return float(score / n_entities)


@register_metric("C_mr", category="metamorphic_sota")
class MRCoverage(BaseAdequacyMetric):
    """
    MR coverage: fraction of the subject's MRs exercised by at least one pair of the suite.
    This is the MR-side test requirement underlying k-MR coverage [Fu24].

        C_mr(T) = |{MR(t) : t ∈ T}| / |S_MR|
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0 or len(suite_indices) == 0:
            return 0.0
        mr_ids = _labels(telemetry, "mr_ids", len(elements))
        if mr_ids is None:
            return 0.0
        n_mrs = telemetry.get("n_mrs") or len(np.unique(mr_ids))
        used = len(np.unique(mr_ids[np.asarray(suite_indices, dtype=int)]))
        return float(min(used / max(int(n_mrs), 1), 1.0))
