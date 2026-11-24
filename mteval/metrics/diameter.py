"""
Test Set Diameter (TSDm) over execution profiles.

Reference:
  [Feldt16] R. Feldt, S. Poulding, D. Clark, S. Yoo. "Test Set Diameter: Quantifying the
            Diversity of Sets of Test Cases". ICST 2016, 223-233.

TSDm is the multiset Normalised Compression Distance. This implementation uses the NCD1
form of Cohen & Vitányi, as is common for TSDm:

    NCD1(X) = (C(X) - min_{x ∈ X} C(x)) / max_{x ∈ X} C(X \\ {x})

where C is the compressed length. Each element x is the execution profile of one pair
(packed source and follow-up coverage bits), restricted to entities covered by at least
one selected pair; dropping columns that are zero for every item does not change the
relative information content.

Cost: |T| + 1 compressions of the whole set. Measured on 200 pairs x 100k entities:
~10 s at zlib level 1 (default), ~25 s at level 6, ~60 s at level 9. Raise
``compression_level`` for a closer NCD approximation when runtime allows.
"""
import zlib
from typing import Any, Dict, List

import numpy as np

from mteval.metrics._arms import get_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric


def _clen(chunks: List[bytes], level: int) -> int:
    return len(zlib.compress(b"".join(chunks), level))


@register_metric("TSD_exec", category="diversity_sota")
class SetDiameterMetric(BaseAdequacyMetric):
    """Test Set Diameter (NCD1) of the suite's execution profiles [Feldt16]."""

    compression_level = 1

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        arms = get_arms(suite_indices, telemetry)
        if arms is None or len(suite_indices) <= 1:
            return 0.0
        src, fol = arms
        active = np.any(src | fol, axis=0)
        if not np.any(active):
            return 0.0
        profiles = np.concatenate([src[:, active], fol[:, active]], axis=1)
        items = [row.tobytes() for row in np.packbits(profiles, axis=1)]

        lvl = self.compression_level
        c_all = _clen(items, lvl)
        c_min_single = min(_clen([x], lvl) for x in items)
        c_max_loo = max(_clen(items[:i] + items[i + 1:], lvl) for i in range(len(items)))
        if c_max_loo == 0:
            return 0.0
        return float(np.clip((c_all - c_min_single) / c_max_loo, 0.0, 1.0))
