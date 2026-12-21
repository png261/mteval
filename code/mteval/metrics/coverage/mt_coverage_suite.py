"""MTcov_suite: MTcov over the MRs present in the suite (provisional, see LIU24_MTCOV)."""

from typing import Any, Dict

import numpy as np

from mteval.metrics._common import get_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import Source
from mteval.references import LIU24_MTCOV

LIU24_MTCOV_SUITE = Source(
    LIU24_MTCOV.cite, "adapted", LIU24_MTCOV.ref, "none", "",
    "UNVERIFIED and PROVISIONAL (see MTcov). Differs from MTcov only in the set of MRs: the geometric mean "
    "runs over the MRs that have at least one pair in the suite, not over all MRs of the pool, so suites "
    "built from m < M MRs are not all scored 0. Use this variant when suites are built from MR subsets.")


@register_metric("MTcov_suite", category="coverage", source=LIU24_MTCOV_SUITE)
class MTCoverageSuite(BaseAdequacyMetric):
    """Geometric mean, over the MRs present in the suite, of each MR's line coverage (provisional).

    An MR's coverage is the fraction of lines hit by the source or follow-up run of that MR's pairs
    in the suite. NaN for an empty suite or missing data; 0 only if some MR's pairs hit no line.
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        mr_ids = telemetry.get("mr_ids")
        idx = np.asarray(suite_indices, dtype=np.intp)
        if mr_ids is None or idx.size == 0:
            return float("nan")
        arms = get_arms(telemetry, "lines", idx)
        if arms is None:
            return float("nan")
        src, fol = arms
        if src.shape[1] == 0:
            return float("nan")
        hit = src > 0 if fol is None else (src > 0) | (fol > 0)
        suite_mrs = np.asarray(mr_ids)[idx]
        covs = np.array([np.mean(np.any(hit[suite_mrs == m], axis=0)) for m in np.unique(suite_mrs)])
        if np.any(covs == 0):
            return 0.0
        return float(np.exp(np.mean(np.log(covs))))
