"""
Spectrum-Based Fault Localization (SBFL) metrics from execution spectra.
"""

import numpy as np

def compute_ochiai(a_ep: np.ndarray, a_ef: np.ndarray, a_np: np.ndarray, a_nf: np.ndarray) -> np.ndarray:
    """
    Compute Ochiai suspiciousness score:
    Score = a_ef / sqrt((a_ef + a_nf) * (a_ef + a_ep))
    """
    denominator = np.sqrt((a_ef + a_nf) * (a_ef + a_ep))
    with np.errstate(divide="ignore", invalid="ignore"):
        scores = np.where(denominator > 0, a_ef / denominator, 0.0)
    return scores

def compute_tarantula(a_ep: np.ndarray, a_ef: np.ndarray, a_np: np.ndarray, a_nf: np.ndarray) -> np.ndarray:
    """
    Compute Tarantula suspiciousness score:
    Score = (a_ef / (a_ef + a_nf)) / ((a_ef / (a_ef + a_nf)) + (a_ep / (a_ep + a_np)))
    """
    total_failed = a_ef + a_nf
    total_passed = a_ep + a_np
    with np.errstate(divide="ignore", invalid="ignore"):
        fail_ratio = np.where(total_failed > 0, a_ef / total_failed, 0.0)
        pass_ratio = np.where(total_passed > 0, a_ep / total_passed, 0.0)
        denom = fail_ratio + pass_ratio
        scores = np.where(denom > 0, fail_ratio / denom, 0.0)
    return scores
