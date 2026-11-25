"""MTcov: MR-aware coverage (Liu, Li, Tao & Zheng, QRS-C 2024) -- PROVISIONAL.

The paper is paywalled and no code was found, so this follows this project's description of
MTcoverage: the geometric mean, over the pool's MRs, of each MR's statement coverage, where an MR's
coverage is the fraction of lines hit by the source or follow-up run of that MR's pairs in the
suite. An MR with no pair in the suite has coverage 0 and so the score is 0. See LIU24_MTCOV.
"""

from typing import Any, Dict

import numpy as np

from mteval.metrics._common import get_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import LIU24_MTCOV


@register_metric("MTcov", category="coverage", source=LIU24_MTCOV)
class MTCoverage(BaseAdequacyMetric):
    """Geometric mean over MRs of per-MR line coverage (provisional definition)."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        mr_ids = telemetry.get("mr_ids")
        idx = np.asarray(suite_indices, dtype=np.intp)
        if mr_ids is None:
            return float("nan")
        mr_ids = np.asarray(mr_ids)
        arms = get_arms(telemetry, "lines", idx)
        if arms is None:
            return float("nan")
        src, fol = arms
        if src.shape[1] == 0:
            return float("nan")
        hit = src > 0 if fol is None else (src > 0) | (fol > 0)
        covs = []
        for m in np.unique(mr_ids):
            rows = mr_ids[idx] == m
            covs.append(float(np.mean(np.any(hit[rows], axis=0))) if rows.any() else 0.0)
        cov_arr = np.array(covs)
        if np.any(cov_arr == 0):
            return 0.0
        return float(np.exp(np.mean(np.log(cov_arr))))
