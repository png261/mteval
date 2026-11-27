"""Delta-tau = tau(scores, faults) - tau(baseline_scores, faults), with a paired bootstrap"""

from typing import Tuple
import numpy as np
from scipy import stats
from mteval.meta_metrics._common import as_arrays
from mteval.meta_metrics.association.kendall_tau import kendall_tau


# ------------------------------------------- 5. comparing two metrics / many hypotheses
def paired_delta_tau(
    scores, baseline_scores, faults, n_boot: int = 500, seed: int = 2026
) -> Tuple[float, Tuple[float, float], float]:
    """
    Delta-tau = tau(scores, faults) - tau(baseline_scores, faults), with a paired bootstrap
    95% percentile CI and a two-sided bootstrap p-value (suites are resampled jointly, so the
    pairing between the two metrics is preserved).
    """
    s, b, f = as_arrays(scores, baseline_scores, faults)

    def delta_tau(s_, b_, f_, axis=-1):
        return kendall_tau(s_, f_)[0] - kendall_tau(b_, f_)[0]

    delta = delta_tau(s, b, f)
    res = stats.bootstrap((s, b, f), delta_tau, paired=True, vectorized=False,
                          n_resamples=n_boot, confidence_level=0.95, method="percentile",
                          random_state=np.random.default_rng(seed))
    deltas = res.bootstrap_distribution
    ci = (float(res.confidence_interval.low), float(res.confidence_interval.high))
    # add-one smoothing: a bootstrap p-value can never be exactly 0
    n_b = len(deltas)
    p = float(min(1.0, 2.0 * min((np.sum(deltas <= 0) + 1) / (n_b + 1), (np.sum(deltas >= 0) + 1) / (n_b + 1))))
    return float(delta), ci, p
