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

Checked against the paper text only (no original code was published). The paper evaluates statement and
branch coverage and black-box criteria; function coverage ("func") is an extra base criterion here.

Required telemetry: "mr_ids"; optional "source_ids" (required for k >= 2; for k = 1 each row is its own
source input) and "mr_evaluated" (rows whose MR check did not run are excluded from Coop).
"""

from typing import Any, Dict
import numpy as np
from mteval.metrics._common import _warn_once, get_arms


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
    if sid is None and k >= 2:
        # With one source per row |S_RO(t)| is always 1, so k >= 2 would be a constant fraction of
        # the k = 1 score (1/k) and carry no information: report it as undefined instead.
        _warn_once(f"telemetry has no 'source_ids'; k-MR adequacy with k={k} is undefined (NaN)")
        return None
    sid = suite_indices if sid is None else np.asarray(sid)[suite_indices]
    evaluated = telemetry.get("mr_evaluated")
    evaluated = (np.ones(len(suite_indices), bool) if evaluated is None
                 else np.asarray(evaluated, bool)[suite_indices])

    _, s_inv = np.unique(sid, return_inverse=True)
    _, m_inv = np.unique(mr, return_inverse=True)
    n_s = int(np.max(s_inv)) + 1

    # Coverage of each distinct source input (union over its rows)
    order = np.argsort(s_inv, kind="stable")
    starts = np.flatnonzero(np.r_[True, np.diff(s_inv[order]) != 0])
    cov = np.maximum.reduceat((src[order] > 0).view(np.uint8), starts, axis=0).astype(bool)

    # |S_RO(t)|: distinct MRs associated with each source input
    pairs = np.unique(np.stack([s_inv[evaluated], m_inv[evaluated]], axis=1), axis=0)
    n_mr = np.bincount(pairs[:, 0], minlength=n_s) if len(pairs) else np.zeros(n_s, int)

    score_t = np.minimum(n_mr / float(k), 1.0)               # ε(|S_RO(t)| / k)
    return np.max(np.where(cov, score_t[:, None], 0.0), axis=0)
