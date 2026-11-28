"""
Verification of Metamorphic Relations against numerical tolerances.
"""

from typing import Union, Tuple
import numpy as np

def check_relative_tolerance(
    val_actual: Union[float, np.ndarray],
    val_expected: Union[float, np.ndarray],
    atol: float = 1e-8,
    rtol: float = 1e-5
) -> Tuple[bool, float]:
    """
    Element-wise check |actual - expected| <= atol + rtol * |expected| (numpy.isclose).
    Returns (passed, max_abs_discrepancy). Shapes must match; empty inputs trivially pass.
    """
    a = np.asarray(val_actual, dtype=float)
    e = np.asarray(val_expected, dtype=float)
    if a.shape != e.shape:
        raise ValueError(f"shape mismatch: {a.shape} vs {e.shape}")
    if a.size == 0:
        return True, 0.0
    passed = bool(np.all(np.isclose(a, e, rtol=rtol, atol=atol)))
    return passed, float(np.max(np.abs(a - e)))
