"""
Distance-based execution-difference metrics.

Cao, Zhou & Chen, "On the Correlation between the Effectiveness of Metamorphic Relations
and Dissimilarities of Test Case Executions", QSIC 2013, Sec. II-B/C. Profiles are
vectors of hit counts per statement (S*) or branch (B*); per-pair distances are not
normalized; the suite value is the mean over the suite's pairs (the paper's per-MR mean):

    SCMD / BCMD : sum_i |x_i - x'_i| with x_i in {0,1} (covered or not)
    SFMD / BFMD : sum_i |x_i - x'_i| on raw hit counts
    SFHD / BFHD : sum_i [x_i != x'_i] on raw hit counts

The ED_* metrics below are this project's own normalized variants (NOT defined by Cao et al.):

For every MG i, a distance d_i ∈ [0, 1] between the source execution and the
follow-up execution is computed; the suite score is the mean (ED_*) or the
max (ED_*_max) of d_i over the suite. Pool-level distances are computed once
and cached in the telemetry dict, so repeated suite sampling is cheap.

    ED_jaccard  : 1 - |A ∩ B| / |A ∪ B|  on covered-line sets
    ED_weighted : weighted-Jaccard (Ruzicka) distance on log2(1 + hit counts)
                  1 - Σ min(a, b) / Σ max(a, b)
    ED_cosine   : 1 - cos(a, b) on raw hit-count vectors
    ED_edit     : normalized Levenshtein distance on ordered execution traces
                  lev(s, f) / max(|s|, |f|)    (needs telemetry["traces"])

Unlike ``D_dist`` (distance *between different tests* = suite diversity), these
measure how differently the two executions of the *same* MR pair behave.

Edit distance uses ``rapidfuzz``. Traces longer than ``telemetry.get("trace_max_len", 20000)``
are first run-length compressed, then truncated with a warning.
"""

from typing import Any, Dict, Sequence

import numpy as np

from mteval.metrics._arms import _warn_once, cache, raw_array, split_arms, take_rows
from mteval.metrics.base import BaseAdequacyMetric, register_metric

from rapidfuzz.distance import Levenshtein as _rf_lev


# ----------------------------------------------------------------- pair distances
def jaccard_distance(src: np.ndarray, fol: np.ndarray) -> np.ndarray:
    a, b = src > 0, fol > 0
    union = np.sum(a | b, axis=1)
    inter = np.sum(a & b, axis=1)
    return np.where(union > 0, 1.0 - inter / np.maximum(union, 1), 0.0)


def weighted_jaccard_distance(src: np.ndarray, fol: np.ndarray) -> np.ndarray:
    a = np.log2(src.astype(np.float32) + 1.0)
    b = np.log2(fol.astype(np.float32) + 1.0)
    mx = np.sum(np.maximum(a, b), axis=1)
    mn = np.sum(np.minimum(a, b), axis=1)
    return np.where(mx > 0, 1.0 - mn / np.where(mx > 0, mx, 1.0), 0.0)


def cosine_distance(src: np.ndarray, fol: np.ndarray) -> np.ndarray:
    a, b = src.astype(np.float32), fol.astype(np.float32)
    na, nb = np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1)
    dot = np.einsum("ij,ij->i", a, b, dtype=np.float64)
    both_zero = (na == 0) & (nb == 0)
    one_zero = (na == 0) ^ (nb == 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        d = 1.0 - dot / (na * nb)
    d = np.where(both_zero, 0.0, np.where(one_zero, 1.0, d))
    return np.clip(d, 0.0, 1.0)


def levenshtein(s: Sequence[int], f: Sequence[int]) -> int:
    """Edit distance between two int sequences (insert/delete/substitute cost 1), via rapidfuzz."""
    return int(_rf_lev.distance(list(s), list(f)))


# ------------------------------------------------ Cao et al. (QSIC 2013) distances
def cmd_distance(src: np.ndarray, fol: np.ndarray) -> np.ndarray:
    """Coverage Manhattan distance: number of elements covered by exactly one execution."""
    return np.sum((src > 0) != (fol > 0), axis=1).astype(float)


def fmd_distance(src: np.ndarray, fol: np.ndarray) -> np.ndarray:
    """Frequency Manhattan distance on raw hit counts."""
    return np.abs(src.astype(np.int64) - fol.astype(np.int64)).sum(axis=1).astype(float)


def fhd_distance(src: np.ndarray, fol: np.ndarray) -> np.ndarray:
    """Frequency Hamming distance: number of elements whose hit counts differ."""
    return np.sum(src != fol, axis=1).astype(float)


def _rle(seq: np.ndarray) -> np.ndarray:
    if len(seq) == 0:
        return seq
    keep = np.ones(len(seq), bool)
    keep[1:] = seq[1:] != seq[:-1]
    return seq[keep]


def normalized_edit_distance(s, f, max_len: int = 20000) -> float:
    s, f = np.asarray(s, dtype=np.int64), np.asarray(f, dtype=np.int64)
    if max(len(s), len(f)) > max_len:
        s, f = _rle(s), _rle(f)
        if max(len(s), len(f)) > max_len:
            _warn_once(f"execution traces truncated to {max_len} events for ED_edit")
            s, f = s[:max_len], f[:max_len]
    denom = max(len(s), len(f))
    return 0.0 if denom == 0 else levenshtein(s, f) / denom


# ------------------------------------------------------------ pool-level caching
_VECTOR_DISTANCES = {
    "jaccard": jaccard_distance,
    "weighted": weighted_jaccard_distance,
    "cosine": cosine_distance,
    "cmd": cmd_distance,
    "fmd": fmd_distance,
    "fhd": fhd_distance,
}


def pool_pair_distances(telemetry: Dict[str, Any], kind: str, key: str = "lines"):
    """d_i for every MG in the pool (cached). None if the needed data is missing."""
    c = cache(telemetry)
    ck = f"ed::{kind}::{key}"
    if ck in c:
        return c[ck]
    if kind == "edit":
        traces = telemetry.get("traces")
        if traces is None:
            _warn_once("telemetry has no 'traces'; ED_edit returns NaN")
            return None
        max_len = int(telemetry.get("trace_max_len", 20000))
        d = np.array([normalized_edit_distance(s, f, max_len) for s, f in traces])
    else:
        arr = raw_array(telemetry, key)
        if arr is None:
            _warn_once(f"telemetry has no '{key}' data; ED_{kind} returns NaN")
            return None
        fn, n = _VECTOR_DISTANCES[kind], len(arr)
        row_elems = int(np.prod(arr.shape[1:])) or 1
        chunk = max(1, int(telemetry.get("distance_chunk_elems", 2e7)) // row_elems)
        parts = []
        for i in range(0, n, chunk):
            src, fol = split_arms(take_rows(arr, np.arange(i, min(n, i + chunk))), telemetry)
            if fol is None:
                raise ValueError("execution-difference metrics need paired data")
            parts.append(fn(src, fol))
        d = np.concatenate(parts) if parts else np.zeros(0)
    c[ck] = d
    return d


class _EDBase(BaseAdequacyMetric):
    kind = "jaccard"
    key = "lines"
    agg = "mean"

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        d = pool_pair_distances(telemetry, self.kind, self.key)
        if d is None:
            return float("nan")
        sel = d[np.asarray(suite_indices)]
        if sel.size == 0:
            return 0.0
        return float(np.max(sel) if self.agg == "max" else np.mean(sel))


def _register_variants():
    for kind in ("jaccard", "weighted", "cosine", "edit"):
        for agg in ("mean", "max"):
            name = f"ED_{kind}" + ("_max" if agg == "max" else "")
            cls = type(name, (_EDBase,), {
                "kind": kind, "agg": agg,
                "__doc__": f"{agg} over MGs of the {kind} source/follow-up execution distance"})
            globals()[name] = register_metric(name, category="exec_distance")(cls)


_register_variants()


def _register_cao():
    for prefix, key in (("S", "lines"), ("B", "branches")):
        for kind in ("cmd", "fmd", "fhd"):
            name = f"{prefix}{kind.upper()}"
            cls = type(name, (_EDBase,), {
                "kind": kind, "key": key, "agg": "mean",
                "__doc__": f"Cao et al. (QSIC 2013) {name}: mean over the suite's MGs"})
            globals()[name] = register_metric(name, category="exec_distance_cao")(cls)


_register_cao()
