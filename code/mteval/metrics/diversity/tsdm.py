"""TSDm: Test Set Diameter (Feldt et al., ICST 2016) over the suite's MT pairs.

Port of ``ncdl`` in robertfeldt/InfoTheory.jl (src/ncd.jl, commit 54510323), the greedy O(n^2)
approximation of the NCD for multisets (Cohen & Vitanyi, arXiv:1212.5711) that the paper uses:

    Y_0 = X; at each step drop the element whose removal leaves the largest compressed size;
    NCD1(Y) = (C(Y) - min_{y in Y} C(y)) / max_{y in Y} C(Y \\ {y});
    TSDm(X) = max over the steps (while |Y| >= 2) of NCD1(Y).

C is the zlib (level 9) compressed length, strings are concatenated without a separator, and no
compressor header is subtracted, exactly as in ``ncdl``. One element = one MT pair: its source input
followed by its follow-up input. Higher means a more diverse suite. Reads telemetry['inputs'].
"""

import zlib
from typing import Any, Dict, List, Sequence

import numpy as np

from mteval.metrics._common import cache
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import FELDT_TSDM


def clen(data: bytes) -> int:
    """Compressed length, as LibzCompressor(level=9): zlib stream, no gzip header."""
    return len(zlib.compress(data, 9))


def ncdl(xs: Sequence[bytes]) -> float:
    """NCD for a multiset of byte strings (greedy), as InfoTheory.jl's ncdl. Returns 0.0 for < 2 elements."""
    n = len(xs)
    if n < 2:
        return 0.0
    gxs = [clen(x) for x in xs]
    selected = [True] * n
    numselected = n
    maxncd1 = -10.0
    while numselected >= 2:
        max_minus1, largest = -np.inf, -1
        for i in range(n):  # Julia iterates a Set; ties are broken by the first maximum found
            if not selected[i]:
                continue
            selected[i] = False
            g = clen(b"".join(x for x, s in zip(xs, selected) if s))
            selected[i] = True
            if g > max_minus1:
                max_minus1, largest = g, i
        whole = clen(b"".join(x for x, s in zip(xs, selected) if s))
        ncd1 = (whole - min(g for g, s in zip(gxs, selected) if s)) / max_minus1
        maxncd1 = max(maxncd1, ncd1)
        selected[largest] = False
        numselected -= 1
    return float(maxncd1)


def pair_elements(telemetry: Dict[str, Any]) -> List[bytes] | None:
    c = cache(telemetry)
    if "tsdm_elements" not in c:
        inputs = telemetry.get("inputs")
        c["tsdm_elements"] = None if inputs is None else [(a + b).encode("utf-8") for a, b in inputs]
    return c["tsdm_elements"]


@register_metric("TSDm", category="input_diversity", source=FELDT_TSDM)
class TestSetDiameter(BaseAdequacyMetric):
    """Test Set Diameter of the multiset of the suite's pair inputs (NCD for multisets, zlib)."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elems = pair_elements(telemetry)
        if elems is None:
            return float("nan")
        return ncdl([elems[int(i)] for i in np.asarray(suite_indices, dtype=np.intp)])
