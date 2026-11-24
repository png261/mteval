"""
k-MR coverage criterion and adequacy measurement —
Fu, Sun, Zhang & Liu, "Test Adequacy for Metamorphic Testing: Criteria,
Measurement, and Implication", arXiv:2412.20692.

Coop ⊆ T_s × S_MR : source input t is associated with MR_j if an MG <t, R_in(t)>
                    of MR_j exists and its outputs were checked by R_out.
S_RO(t)           = { MR | <t, MR> ∈ Coop }
Requirements      E = elements of a base criterion C_c (lines / branches / functions),
                    satisfied by a *source* input when its execution covers them.

k-MR criterion (Def. 4): ∀ r ∈ E  ∃ t ∈ T_s : sat(t, r) ∧ |S_RO(t)| ≥ k

Measurement (Def. 5):
    C^k_MT(C_c) = (1/|E|) Σ_r K(sat(r, T_s), Coop)
    K(T') = max_{t ∈ T'} min(|S_RO(t)| / k, 1)   (0 if T' = ∅)

Registered metrics (g ∈ {line, branch, func}, k ∈ {1, 2, 3}):
    A_kMR{k}_{g} : graded adequacy C^k_MT            (Def. 5)
    C_kMR{k}_{g} : fraction of requirements fully satisfying the criterion (K = 1)
For other k use ``KMRAdequacy(k=..., granularity=...)`` directly.

Required telemetry: "mr_ids"; optional "source_ids" (default: each row is its own
source input) and "mr_evaluated" (rows whose MR check did not run are excluded from Coop).
"""

from typing import Any, Dict

import numpy as np

from mteval.metrics._arms import GRANULARITY_KEYS, get_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric


def kmr_requirement_scores(suite_indices: np.ndarray, telemetry: Dict[str, Any],
                           key: str, k: int):
    """Per-requirement score K_r ∈ [0, 1], shape (E,). None if data missing."""
    if k < 1:
        raise ValueError("k must be >= 1")
    suite_indices = np.asarray(suite_indices)
    arms = get_arms(telemetry, key, suite_indices)
    if arms is None or telemetry.get("mr_ids") is None:
        return None
    src, _ = arms  # requirements are satisfied by SOURCE inputs
    n_e = src.shape[1]
    if len(suite_indices) == 0:
        return np.zeros(n_e)

    mr = np.asarray(telemetry["mr_ids"])[suite_indices]
    sid = telemetry.get("source_ids")
    sid = suite_indices if sid is None else np.asarray(sid)[suite_indices]
    evaluated = telemetry.get("mr_evaluated")
    evaluated = (np.ones(len(suite_indices), bool) if evaluated is None
                 else np.asarray(evaluated, bool)[suite_indices])

    _, s_inv = np.unique(sid, return_inverse=True)
    _, m_inv = np.unique(mr, return_inverse=True)
    n_s = s_inv.max() + 1

    # Coverage of each distinct source input (union over its rows)
    order = np.argsort(s_inv, kind="stable")
    starts = np.flatnonzero(np.r_[True, np.diff(s_inv[order]) != 0])
    cov = np.maximum.reduceat((src[order] > 0).view(np.uint8), starts, axis=0).astype(bool)

    # |S_RO(t)|: distinct MRs associated with each source input
    pairs = np.unique(np.stack([s_inv[evaluated], m_inv[evaluated]], axis=1), axis=0)
    n_mr = np.bincount(pairs[:, 0], minlength=n_s) if len(pairs) else np.zeros(n_s, int)

    score_t = np.minimum(n_mr / float(k), 1.0)               # ε(|S_RO(t)| / k)
    return np.max(np.where(cov, score_t[:, None], 0.0), axis=0)


class KMRAdequacy(BaseAdequacyMetric):
    """Graded k-MR adequacy C^k_MT(C_c)."""
    k = 3
    granularity = "line"

    def __init__(self, k: int = None, granularity: str = None, **kwargs):
        super().__init__(**kwargs)
        if k is not None:
            self.k = int(k)
        if granularity is not None:
            self.granularity = granularity

    def _scores(self, suite_indices, telemetry):
        return kmr_requirement_scores(suite_indices, telemetry,
                                      GRANULARITY_KEYS[self.granularity], self.k)

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        s = self._scores(suite_indices, telemetry)
        return float("nan") if s is None or s.size == 0 else float(np.mean(s))


class KMRCoverage(KMRAdequacy):
    """Fraction of requirements for which the k-MR condition holds (K_r = 1).

    Project extension: the paper's criterion (Def. 4) is all-or-nothing, i.e. it holds
    exactly when this value (or A_kMR) equals 1.0."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        s = self._scores(suite_indices, telemetry)
        return float("nan") if s is None or s.size == 0 else float(np.mean(s >= 1.0))


def _register_variants():
    for g in GRANULARITY_KEYS:
        for k in (1, 2, 3):
            for base, prefix, doc in ((KMRAdequacy, "A", "adequacy C^k_MT"),
                                      (KMRCoverage, "C", "criterion satisfaction")):
                name = f"{prefix}_kMR{k}_{g}"
                cls = type(name, (base,), {"k": k, "granularity": g,
                                           "__doc__": f"k-MR {doc}, k={k}, base={g}"})
                globals()[name] = register_metric(name, category="metamorphic_kmr")(cls)


_register_variants()
