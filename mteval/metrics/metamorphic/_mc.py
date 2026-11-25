"""
Metamorphic Coverage (MC) — Ba, Jiang & Rigger, "Metamorphic Coverage", arXiv:2508.16307 (2025).

Pair level :  MC(t) = Cov(t_a) △ Cov(t_b)      (symmetric difference, "differential coverage")
Suite level:  MC(T) = ⋃_{t ∈ T} MC(t)
Reported   :  |MC(T)| / |coverable elements|   (paper reports MC as % of code)

If a side of an MR has several inputs, their coverage is unioned before the
symmetric difference; the telemetry collectors in ``mteval.telemetry`` already
merge multi-input sides into one arm, so here each row has exactly two arms.

Cov() can be any criterion; the paper uses line coverage by default and also
evaluates branch and function coverage, so all three are registered.

Denominator: the paper gives none; the authors' artifact divides by gcovr's totals for `src/`, so the
telemetry must list never-executed (count-0) elements too, otherwise the fraction is overstated.

Verified against the artifact https://github.com/nus-test/metamorphic_coverage (diff_cov()), see mteval/references.py.

Note: the legacy ``C_diff`` metric computes the same quantity on
``telemetry["elements"]``; ``MC_line`` is the granularity-aware version.
"""

from typing import Any, Dict
import numpy as np
from mteval.metrics._common import get_arms
from mteval.metrics.base import BaseAdequacyMetric


def mc_mask(suite_indices: np.ndarray, telemetry: Dict[str, Any], key: str):
    """Boolean (E,) mask of elements in MC(T), or None if data is missing."""
    arms = get_arms(telemetry, key, suite_indices)
    if arms is None:
        return None
    src, fol = arms
    if fol is None:
        raise ValueError(f"MC needs paired (source, follow-up) data for '{key}'")
    return np.any((src > 0) ^ (fol > 0), axis=0)


class MCBase(BaseAdequacyMetric):
    key = "lines"

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        mask = mc_mask(suite_indices, telemetry, self.key)
        if mask is None or mask.size == 0:
            return float("nan")
        return float(np.mean(mask))

    def covered_count(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> int:
        """|MC(T)| as an absolute count (the paper's set-valued form)."""
        mask = mc_mask(suite_indices, telemetry, self.key)
        return 0 if mask is None else int(mask.sum())
