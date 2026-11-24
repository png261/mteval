"""
Shared helpers for reading source / follow-up arms out of pair telemetry.

Telemetry ``elements`` is either a dense array of shape (N_pairs, 2, N_elements)
(or a LazyElementsArray with the same shape), or a legacy 2D array where each row
stores the source arm in the first half and the follow-up arm in the second half.
"""
from typing import Any, Dict, Optional, Tuple

import numpy as np


def get_arms(
    suite_indices: np.ndarray, telemetry: Dict[str, Any]
) -> Optional[Tuple[np.ndarray, np.ndarray]]:
    """
    Return boolean coverage matrices ``(src, fol)``, each of shape (n_selected, N_elements).

    Returns None when no usable element telemetry is available.
    """
    elements = telemetry.get("elements")
    if elements is None or len(elements) == 0 or len(suite_indices) == 0:
        return None
    selected = elements[np.asarray(suite_indices, dtype=int)]
    if selected.ndim == 3 and selected.shape[1] >= 2:
        return selected[:, 0, :] > 0, selected[:, 1, :] > 0
    flat = np.asarray(selected).reshape(len(suite_indices), -1)
    mid = flat.shape[1] // 2
    if mid == 0:
        return None
    return flat[:, :mid] > 0, flat[:, mid:2 * mid] > 0
