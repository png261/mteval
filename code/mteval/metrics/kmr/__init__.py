"""kmr metrics (one module per metric)."""

from mteval.metrics.kmr.a_kmr import KMRAdequacy  # noqa: F401  (registers a_kmr)
from mteval.metrics.kmr.c_kmr import KMRCoverage  # noqa: F401  (registers c_kmr)

__all__ = ["KMRAdequacy", "KMRCoverage"]
