"""Strict relative MT-aware mutation score: MS_mt_rel counting only genuine MR violations (no crash cells)."""

from typing import Any, Dict

import numpy as np

from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.metrics.fault._mutation import drop_excluded_pairs, valid_mask
from mteval.provenance import novel


def strict_detection_matrix(telemetry: Dict[str, Any]):
    """bool (n_mutants, n_pairs): MR violated AND no crash / timeout in that cell, without the MRs the
    ground truth leaves out (Z3: SAE). None without mutation data."""
    strict = telemetry.get("kill_matrix_strict")
    if strict is not None:
        return drop_excluded_pairs(np.asarray(strict, dtype=bool), telemetry)
    kill = telemetry.get("kill_matrix")
    if kill is None:
        return None
    kill = np.asarray(kill, dtype=bool)
    crash = telemetry.get("crash_matrix")
    return drop_excluded_pairs(kill if crash is None else kill & ~np.asarray(crash, dtype=bool), telemetry)


@register_metric("MS_mt_rel_strict", category="mutation",
                 source=novel("MS_mt_rel on kill_matrix_strict (kill & ~crash): the paper's ground truth"))
class StrictRelativeMTMutationScore(BaseAdequacyMetric):
    """Strict relative MT-aware mutation score (the paper's ground truth, Sec. IV-C):

        M* = { valid mu : some pair p of the pool kills mu strictly }
        MS(T) = | { mu in M* : some p in T kills mu strictly } | / |M*|

    A strict kill is an MR violation in a cell with no crash or timeout, so crash-induced output
    changes are not counted. NaN when there is no mutation data or no mutant is strictly killable.
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        det = strict_detection_matrix(telemetry)
        if det is None or det.shape[0] == 0:
            return float("nan")
        killable = det.any(axis=1) & valid_mask(telemetry, det.shape[0])
        n_killable = int(killable.sum())
        if n_killable == 0:
            return float("nan")
        suite = np.asarray(suite_indices, dtype=np.intp)
        killed = det[:, suite].any(axis=1) if suite.size else np.zeros(det.shape[0], dtype=bool)
        return float(np.count_nonzero(killed & killable) / n_killable)
