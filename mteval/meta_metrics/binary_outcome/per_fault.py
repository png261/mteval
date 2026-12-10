"""Per-fault binary-outcome correlations, as in Just et al. (FSE 2014).

Just et al. label every (suite, fault) pair as detected / not detected and correlate the suites'
scores with that label *for each fault separately*; faults that every suite (or no suite) detects
are excluded because the correlation is undefined. The registered ``point_biserial`` /
``rank_biserial`` use one aggregate label ("detected at least one fault"), which is almost always
constant when there are many faults. These functions take the full suite x fault matrix instead.

They are not in ``META_METRICS`` because the registry contract takes a 1-D ``faults`` vector.
Unlike the registered meta-metrics, undefined results are NaN (not 0.0) so that they are never
averaged in as "no association".
"""

from typing import Any, Dict, Sequence

import numpy as np
from scipy import stats

from mteval.meta_metrics._common import a12, is_constant
from mteval.provenance import Source

JUST14_PER_FAULT = Source(
    "Just, Jalali, Inozemtseva, Ernst, Holmes & Fraser, Are Mutants a Valid Substitute for Real Faults in Software "
    "Testing?, FSE 2014", "faithful", "Sec. 3.3: per-fault (suite, fault) detection label, point-biserial correlation",
    "paper", "", "no original code found; rank-biserial (2*AUC-1) is offered as the rank-based counterpart")

METHODS = ("point_biserial", "rank_biserial")


def suite_fault_matrix(fault_detect, suites: Sequence[Sequence[int]]) -> np.ndarray:
    """bool (n_suites, n_faults): suite s detects fault f when any pair of s detects f.

    ``fault_detect`` is bool (n_faults, n_pairs), e.g. the rows of a (strict) kill matrix that
    belong to real or seeded faults, or the whole kill matrix to treat each mutant as a fault.
    """
    det = np.asarray(fault_detect, dtype=bool)
    out = np.zeros((len(suites), det.shape[0]), dtype=bool)
    for i, s in enumerate(suites):
        idx = np.asarray(s, dtype=np.intp)
        if idx.size:
            out[i] = det[:, idx].any(axis=1)
    return out


def _one_fault(scores: np.ndarray, label: np.ndarray, method: str) -> float:
    if label.all() or not label.any() or is_constant(scores):
        return float("nan")
    if method == "point_biserial":
        return float(stats.pointbiserialr(label, scores).statistic)
    return float(2.0 * a12(scores[label], scores[~label]) - 1.0)


def per_fault_correlation(scores, detect, method: str = "point_biserial") -> Dict[str, Any]:
    """Correlate ``scores`` (n_suites,) with each column of ``detect`` (n_suites, n_faults).

    Returns ``{"mean", "median", "n_used", "n_faults", "values"}`` where ``values`` has one entry
    per fault (NaN for excluded faults) and mean / median are over the used faults only (NaN if none).
    """
    if method not in METHODS:
        raise ValueError(f"method must be one of {METHODS}")
    s = np.asarray(scores, dtype=float).ravel()
    d = np.asarray(detect, dtype=bool)
    if d.ndim != 2 or d.shape[0] != s.size:
        raise ValueError("detect must have shape (n_suites, n_faults) matching scores")
    if not np.all(np.isfinite(s)):
        raise ValueError("scores contain NaN or inf; drop non-finite suites first")
    values = np.array([_one_fault(s, d[:, j], method) for j in range(d.shape[1])])
    used = values[np.isfinite(values)]
    return {
        "mean": float(np.mean(used)) if used.size else float("nan"),
        "median": float(np.median(used)) if used.size else float("nan"),
        "n_used": int(used.size),
        "n_faults": int(d.shape[1]),
        "values": values,
    }


def per_fault_point_biserial(scores, detect) -> float:
    """Mean per-fault point-biserial correlation (Just et al. 2014). NaN if no fault qualifies."""
    return per_fault_correlation(scores, detect, "point_biserial")["mean"]


def per_fault_rank_biserial(scores, detect) -> float:
    """Mean per-fault rank-biserial correlation (2*AUC-1). NaN if no fault qualifies."""
    return per_fault_correlation(scores, detect, "rank_biserial")["mean"]
