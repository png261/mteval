"""
DerSimonian-Laird Random-Effects Meta-Analysis model.

(Cross-checked against statsmodels.stats.meta_analysis.combine_effects: Q, tau^2 and the
pooled effect agree; statsmodels does not clip I^2 at 0 and so is not a drop-in replacement.)
"""

from typing import Dict, Any, List
import numpy as np
from scipy import stats

from mteval.inference.correlations import fisher_z_transform, inv_fisher_z

def _chi2_pvalue(Q: float, df: int) -> float:
    """Chi-squared survival function (exact for tiny p-values, unlike 1 - cdf)."""
    if Q <= 0:
        return 1.0
    return float(stats.chi2.sf(Q, df))

def dersimonian_laird_meta_analysis(
    correlations: List[float],
    sample_sizes: List[int]
) -> Dict[str, Any]:
    """
    Synthesize cross-subject correlation coefficients using DerSimonian-Laird
    Random-Effects model with Fisher z-transformation.
    """
    if len(sample_sizes) != len(correlations):
        raise ValueError("correlations and sample_sizes must have the same length")
    # Subjects with an undefined correlation (NaN: constant metric / constant ground truth) carry no
    # information; they are excluded, never imputed.
    keep = [i for i, (r, n) in enumerate(zip(correlations, sample_sizes))
            if r is not None and np.isfinite(r) and n is not None and np.isfinite(n)]
    correlations = [correlations[i] for i in keep]
    sample_sizes = [sample_sizes[i] for i in keep]
    k = len(correlations)
    if k == 0:
        nan = float("nan")
        return {"pooled_rho": nan, "ci_95": [nan, nan], "q_stat": nan, "p_value": nan,
                "i_squared": nan, "tau2": nan, "num_subjects": 0}
    if k == 1:
        r = float(correlations[0])
        return {"pooled_rho": r, "ci_95": [r, r], "q_stat": 0.0, "p_value": 1.0,
                "i_squared": 0.0, "tau2": 0.0, "num_subjects": 1}

    r_arr = np.array(correlations, dtype=float)
    n_arr = np.array(sample_sizes, dtype=float)

    # 1. Fisher z-transform
    z = np.array([fisher_z_transform(val) for val in r_arr])
    # Variance of Fisher z is 1 / (N - 3)
    v = 1.0 / np.maximum(n_arr - 3.0, 1.0)
    w = 1.0 / v

    # 2. Fixed-effect weighted average
    z_fixed = np.sum(w * z) / np.sum(w)

    # 3. Cochran's Q test of heterogeneity
    Q = float(np.sum(w * (z - z_fixed)**2))
    df = k - 1
    p_val = _chi2_pvalue(Q, df)

    # 4. DerSimonian-Laird between-study variance tau^2
    denom = np.sum(w) - (np.sum(w**2) / np.sum(w))
    tau2 = float(max(0.0, (Q - df) / denom)) if denom > 0 else 0.0

    # 5. Higgins' I^2 (percentage of total variation due to heterogeneity)
    I2 = float(max(0.0, (Q - df) / Q) * 100.0) if Q > 0 else 0.0

    # 6. Random-effects weights and pooled effect
    w_star = 1.0 / (v + tau2)
    sum_w_star = np.sum(w_star)
    z_pooled = float(np.sum(w_star * z) / sum_w_star)
    se_pooled = float(np.sqrt(1.0 / sum_w_star))

    # 95% Confidence Interval on z scale
    z_ci_low = z_pooled - 1.95996 * se_pooled
    z_ci_high = z_pooled + 1.95996 * se_pooled

    # Convert back to correlation scale
    pooled_rho = inv_fisher_z(z_pooled)
    ci_low = inv_fisher_z(z_ci_low)
    ci_high = inv_fisher_z(z_ci_high)

    return {
        "pooled_rho": pooled_rho,
        "ci_95": [ci_low, ci_high],
        "q_stat": Q,
        "p_value": p_val,
        "i_squared": I2,
        "tau2": tau2,
        "num_subjects": k
    }
