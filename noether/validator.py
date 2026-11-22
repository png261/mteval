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
    Check if ||val_actual - val_expected|| <= atol + rtol * ||val_expected||.
    Returns (passed, max_discrepancy).
    """
    diff = np.abs(np.array(val_actual) - np.array(val_expected))
    max_diff = float(np.max(diff))
    threshold = atol + rtol * float(np.max(np.abs(val_expected)))
    return (max_diff <= threshold), max_diff
