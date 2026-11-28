"""
Shared helpers for reading paired (source / follow-up) telemetry.

Telemetry layout expected by the metrics in this package
--------------------------------------------------------
Each row ``i`` of the pool is one metamorphic group (MG): a source execution
and its follow-up execution under one MR.

    telemetry["lines"]      (N, 2, E_line)   hit counts, arm 0 = source, arm 1 = follow-up
    telemetry["branches"]   (N, 2, E_branch) hit counts per branch outcome (arc)
    telemetry["functions"]  (N, 2, E_func)   call counts per function
    telemetry["elements"]   legacy key; used as the line-level fallback
    telemetry["traces"]     length-N list of (src_trace, fol_trace) int sequences
    telemetry["mr_ids"]     (N,) MR identifier of each MG
    telemetry["source_ids"] (N,) source-input identifier of each MG (default: row index)
    telemetry["mr_evaluated"] (N,) bool, optional: MG's output relation was actually
                              checked (False for crash / timeout). Default: all True.

A 2-D array of shape (N, 2*E) is accepted only when
``telemetry["pair_layout"] == "concat"`` (first half = source, second half = follow-up).
Any other 2-D array is treated as single-arm (source-only) data.
"""

from __future__ import annotations

import warnings
from typing import Any, Dict, Optional, Tuple

import numpy as np

GRANULARITY_KEYS = {"line": "lines", "branch": "branches", "func": "functions"}
_FALLBACK = {"lines": "elements"}
_warned: set = set()


def _warn_once(msg: str) -> None:
    if msg not in _warned:
        _warned.add(msg)
        warnings.warn(msg, RuntimeWarning, stacklevel=3)


def is_lazy(arr: Any) -> bool:
    """Array-like loaders (e.g. LazyElementsArray) that support row indexing but must
    NEVER be passed to np.asarray as a whole: without __iter__/IndexError, numpy would
    iterate forever and exhaust RAM."""
    return not isinstance(arr, np.ndarray) and hasattr(arr, "shape") and hasattr(arr, "__getitem__")


def raw_array(telemetry: Dict[str, Any], key: str):
    """Pool-level array for `key` (ndarray or lazy array-like), or None if missing/empty."""
    arr = telemetry.get(key)
    if arr is None and key in _FALLBACK:
        arr = telemetry.get(_FALLBACK[key])
    if arr is None:
        return None
    if is_lazy(arr):
        return None if int(np.prod(arr.shape)) == 0 else arr
    arr = np.asarray(arr)
    return None if arr.size == 0 else arr


def take_rows(arr: Any, rows) -> np.ndarray:
    """Materialize only the requested rows (works for ndarray and lazy arrays)."""
    rows = np.asarray(rows, dtype=np.intp)
    if is_lazy(arr):
        if rows.size == 0:
            return np.zeros((0,) + tuple(arr.shape[1:]), dtype=np.uint8)
        return np.asarray(arr[rows])
    return arr[rows]


def split_arms(arr: np.ndarray, telemetry: Dict[str, Any]) -> Tuple[np.ndarray, Optional[np.ndarray]]:
    """(N_or_k, 2, E) or (N, 2E) -> (src, fol), each (rows, E). fol is None for single-arm data."""
    if arr.ndim == 3:
        if arr.shape[1] >= 2:
            return arr[:, 0, :], arr[:, 1, :]
        return arr[:, 0, :], None
    if arr.ndim == 2:
        if telemetry.get("pair_layout") == "concat":
            mid = arr.shape[1] // 2
            return arr[:, :mid], arr[:, mid:2 * mid]
        return arr, None
    raise ValueError(f"Unsupported telemetry array shape {arr.shape}")


def get_arms(telemetry: Dict[str, Any], key: str, suite_indices: np.ndarray):
    """Return (src, fol) for the selected suite rows, or None if the key is missing."""
    arr = raw_array(telemetry, key)
    if arr is None:
        _warn_once(f"telemetry has no '{key}' data; metrics on it return NaN")
        return None
    return split_arms(take_rows(arr, suite_indices), telemetry)


def paired_arms(telemetry: Dict[str, Any], suite_indices: np.ndarray, key: str = "lines"):
    """(src, fol) boolean-ready arrays for the suite, or None (-> metric returns NaN) when the data
    is missing or single-arm. A 2-D array is only split into arms with pair_layout == "concat"."""
    arms = get_arms(telemetry, key, suite_indices)
    if arms is None:
        return None
    src, fol = arms
    if fol is None:
        _warn_once(f"telemetry '{key}' is single-arm (no follow-up execution); paired metrics return NaN")
        return None
    if src.shape[1] == 0:
        return None
    return src, fol


def flatten_rows(a: np.ndarray) -> np.ndarray:
    """Reshape (k, ...) to (k, prod(...)); unlike reshape(k, -1) this also works for k == 0."""
    a = np.asarray(a)
    return a.reshape(a.shape[0], int(np.prod(a.shape[1:])))


def pool_size(telemetry: Dict[str, Any]) -> int:
    for k in ("lines", "elements", "branches", "functions", "mr_ids", "traces"):
        v = telemetry.get(k)
        if v is not None and len(v) > 0:
            return len(v)
    return 0


def cache(telemetry: Dict[str, Any]) -> Dict[str, Any]:
    """Per-telemetry cache for pool-level precomputation (pair distances etc.)."""
    c = telemetry.get("_mteval_cache")
    if c is None:
        c = {}
        try:
            telemetry["_mteval_cache"] = c
        except TypeError:  # read-only mapping: no caching
            pass
    return c
