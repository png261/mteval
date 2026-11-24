"""
MR Diversity based on the MUT model.

Reference:
  [Xie24] X. Xie, Z. Li, J. Chen, Y. Zhang, X. Wang, P. K. Kudjo. "MUT Model: a metric for
          characterizing metamorphic relations diversity". Software Quality Journal 32,
          1413-1455, 2024. Artifact: https://github.com/VinylLee/MUTModel

The MUT model records, for every (MR, mutant, test case) triple, whether the test case of
that MR kills the mutant (``MRmut[(MR, mutant, tc)] -> bool`` in the authors' artifact).
"MR diversity" between two MRs means how different the faults they tend to detect are.

Adaptation to MTEval: a test case of MR r is a pair whose ``mr_ids`` label is r, and the
kill information comes from ``kill_matrix``. From the MUT table we derive:
  - kill rate   R[r, m] = |{t ∈ P_r : t kills m}| / |P_r|
  - killed set  K_r     = {m : R[r, m] > 0}
  - diversity   div(r_i, r_j) = 1 - |K_i ∩ K_j| / |K_i ∪ K_j|   (Jaccard distance; 0 if both empty)

NOTE: the full paper is paywalled, so the exact diversity formula of [Xie24] could not be
checked. The Jaccard distance over killed-mutant sets follows the paper's stated meaning
("differences in the types of faults that two MRs are inclined to detect"); the kill-rate
table is exposed so that other distance definitions can be plugged in.
"""
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.metrics.mutation import detection_matrix, valid_mask


def mut_model(
    telemetry: Dict[str, Any],
    suite_indices: Optional[np.ndarray] = None,
    include_crashes: bool = False,
) -> Optional[Tuple[List[str], np.ndarray]]:
    """
    Build the MUT kill-rate table restricted to valid mutants.

    Returns (mr_labels, R) with R of shape (n_mrs, n_valid_mutants), or None when
    mutation data or MR labels are missing.
    """
    det = detection_matrix(telemetry, include_crashes)
    mr_ids = telemetry.get("mr_ids")
    if det is None or mr_ids is None:
        return None
    mr_ids = np.asarray(mr_ids)
    suite = np.arange(det.shape[1]) if suite_indices is None else np.asarray(suite_indices, dtype=int)
    if len(suite) == 0:
        return None
    det = det[valid_mask(telemetry, det.shape[0])]
    labels = sorted(set(mr_ids[suite].tolist()))
    rates = np.zeros((len(labels), det.shape[0]))
    for i, r in enumerate(labels):
        pairs = suite[mr_ids[suite] == r]
        rates[i] = det[:, pairs].mean(axis=1)
    return labels, rates


def mr_diversity_matrix(rates: np.ndarray) -> np.ndarray:
    """Pairwise Jaccard distance between the killed-mutant sets of the MRs (rows of rates)."""
    killed = rates > 0
    inter = killed.astype(int) @ killed.T.astype(int)
    sizes = killed.sum(axis=1)
    union = sizes[:, None] + sizes[None, :] - inter
    with np.errstate(divide="ignore", invalid="ignore"):
        div = np.where(union > 0, 1.0 - inter / np.maximum(union, 1), 0.0)
    np.fill_diagonal(div, 0.0)
    return div


def mr_diversity_scores(
    telemetry: Dict[str, Any], suite_indices: Optional[np.ndarray] = None
) -> Dict[str, Any]:
    """Report: MR labels, kill-rate table summary and the pairwise MR diversity matrix."""
    model = mut_model(telemetry, suite_indices)
    if model is None:
        return {}
    labels, rates = model
    div = mr_diversity_matrix(rates)
    return {
        "mrs": labels,
        "n_valid_mutants": int(rates.shape[1]),
        "n_killed_mutants": {r: int((rates[i] > 0).sum()) for i, r in enumerate(labels)},
        "diversity": {
            labels[i]: {labels[j]: float(div[i, j]) for j in range(len(labels)) if j != i}
            for i in range(len(labels))
        },
    }


@register_metric("MR_div", category="mr_diversity")
class MRDiversity(BaseAdequacyMetric):
    """
    Suite-level MR diversity: mean MUT-model diversity over all pairs of distinct MRs used
    by the suite (kill sets computed from the suite's own pairs). 0.0 when the suite uses
    fewer than two MRs.
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        model = mut_model(telemetry, suite_indices)
        if model is None or len(model[0]) < 2:
            return 0.0
        div = mr_diversity_matrix(model[1])
        upper = div[np.triu_indices(len(model[0]), k=1)]
        return float(np.mean(upper))
