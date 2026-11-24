"""
Spectrum-based diagnosability criterion DDU (Density x Diversity x Uniqueness).

Reference:
  [Perez17] A. Perez, R. Abreu, A. van Deursen. "A Test-suite Diagnosability Metric for
            Spectrum-based Fault Localization Approaches". ICSE 2017, 654-664.

The activity matrix A has one row per test pair (an entity is active for the pair if the
source OR the follow-up execution covers it) and one column per instrumented entity.
"""
from typing import Any, Dict, Optional

import numpy as np

from mteval.metrics._arms import get_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric


def _activity_matrix(suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> Optional[np.ndarray]:
    arms = get_arms(suite_indices, telemetry)
    if arms is None or arms[0].shape[1] == 0:
        return None
    return arms[0] | arms[1]


def _density(a: np.ndarray) -> float:
    """Normalised density ρ' = 1 - |1 - 2ρ|, ρ = fraction of 1s in A (ideal ρ = 0.5)."""
    rho = np.count_nonzero(a) / a.size
    return float(1.0 - abs(1.0 - 2.0 * rho))


def _diversity(a: np.ndarray) -> float:
    """Gini-Simpson index over identical test rows: G = 1 - Σ n_i(n_i - 1) / (N(N - 1))."""
    n = a.shape[0]
    if n <= 1:
        return 0.0
    _, counts = np.unique(np.packbits(a, axis=1), axis=0, return_counts=True)
    counts = counts.astype(float)
    return float(1.0 - np.sum(counts * (counts - 1.0)) / (n * (n - 1.0)))


def _uniqueness(a: np.ndarray) -> float:
    """U = |ambiguity groups| / M, an ambiguity group being a set of identical columns."""
    n_groups = len(np.unique(np.packbits(a.T, axis=1), axis=0))
    return float(n_groups / a.shape[1])


@register_metric("DDU", category="diagnosability_sota")
class DDUMetric(BaseAdequacyMetric):
    """DDU(T) = ρ'(A) · G(A) · U(A) [Perez17]."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        a = _activity_matrix(suite_indices, telemetry)
        if a is None:
            return 0.0
        return _density(a) * _diversity(a) * _uniqueness(a)


@register_metric("DDU_density", category="diagnosability_sota")
class DDUDensity(BaseAdequacyMetric):
    """Normalised density term ρ' of DDU [Perez17]."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        a = _activity_matrix(suite_indices, telemetry)
        return 0.0 if a is None else _density(a)


@register_metric("DDU_diversity", category="diagnosability_sota")
class DDUDiversity(BaseAdequacyMetric):
    """Gini-Simpson diversity term G of DDU [Perez17]."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        a = _activity_matrix(suite_indices, telemetry)
        return 0.0 if a is None else _diversity(a)


@register_metric("DDU_uniqueness", category="diagnosability_sota")
class DDUUniqueness(BaseAdequacyMetric):
    """Ambiguity-group uniqueness term U of DDU [Perez17]."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        a = _activity_matrix(suite_indices, telemetry)
        return 0.0 if a is None else _uniqueness(a)
