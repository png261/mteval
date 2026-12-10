"""Random baseline (random_baseline / C_random): a seeded uniform score per suite that ignores the telemetry."""

import hashlib
from typing import Any, Dict

import numpy as np

from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.provenance import novel


def seeded_uniform(suite_indices: np.ndarray, seed: int = 0) -> float:
    """Deterministic U(0, 1) draw keyed by (seed, the suite's set of pair indices).

    The same suite always gets the same score, whatever the call order or process, so runs are
    reproducible; different suites get independent draws. Order of the indices does not matter.
    """
    idx = np.sort(np.asarray(suite_indices, dtype=np.int64).ravel())
    h = hashlib.sha256()
    h.update(np.int64(seed).tobytes())
    h.update(idx.tobytes())
    return int.from_bytes(h.digest()[:8], "little") / 2.0 ** 64


@register_metric("random_baseline", category="baseline_control",
                 source=novel("null baseline: uniform score with a fixed seed, independent of the suite's content"))
@register_metric("C_random", category="baseline_control",
                 source=novel("null baseline: uniform score with a fixed seed, independent of the suite's content"))
class RandomBaselineMetric(BaseAdequacyMetric):
    """Random baseline (random_baseline / C_random): a U(0, 1) score drawn per suite with a fixed seed.

    It reads nothing from the telemetry, so its expected Kendall tau with any ground truth is 0; a
    metric that does not beat it carries no ranking information. The seed is
    ``telemetry["random_seed"]`` (default 0); set it per experiment seed. The old k / N proxy
    is now ``C_size``.
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        return seeded_uniform(suite_indices, int(telemetry.get("random_seed", 0)))
