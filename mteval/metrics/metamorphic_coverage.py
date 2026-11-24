"""
Metamorphic Coverage and per-pair execution-distance criteria.

References:
  [Ba26]  J. Ba, Y. Jiang, M. Rigger. "Metamorphic Coverage". Proc. ACM Softw. Eng. 3(ISSTA),
          ISSTA013, 2026. https://arxiv.org/abs/2508.16307
  [Cao13] Y. Cao, Z. Q. Zhou, T. Y. Chen. "On the Correlation between the Effectiveness of
          Metamorphic Relations and Dissimilarities of Test Case Executions". QSIC 2013, 153-162.
"""
from typing import Any, Dict

import numpy as np

from mteval.metrics._arms import get_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric


@register_metric("MC", category="metamorphic_sota")
class MetamorphicCoverage(BaseAdequacyMetric):
    """
    Metamorphic Coverage (MC) [Ba26].

    For a pair t = (t_a, t_b): MC(t) = Cov(t_a) △ Cov(t_b) (symmetric difference).
    For a suite T: MC(T) = ⋃_{t ∈ T} MC(t), normalised by the number of instrumented entities.
    The coverage granularity (line / branch / function) is whatever ``elements`` holds.

    Numerically identical to ``C_diff``; registered under the paper's name so that
    experiments can cite the metric unambiguously.
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        arms = get_arms(suite_indices, telemetry)
        if arms is None:
            return 0.0
        src, fol = arms
        return float(np.mean(np.any(src ^ fol, axis=0)))


@register_metric("ED_manhattan", category="metamorphic_sota")
class ExecutionManhattanDistance(BaseAdequacyMetric):
    """
    Coverage Manhattan distance between source and follow-up executions [Cao13].

    Per pair: d(t) = |Cov(t_a) △ Cov(t_b)| / N_entities. With branch coverage this is the
    Branch Coverage Manhattan Distance (BCMD), which [Ba26] notes equals |MC(t)|.
    Suite score: mean of d(t) over the pairs in T.

    Unlike MC, which takes the union over pairs, this metric averages, so it rewards
    suites whose pairs diverge strongly on average rather than collectively.
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        arms = get_arms(suite_indices, telemetry)
        if arms is None:
            return 0.0
        src, fol = arms
        n_entities = src.shape[1]
        if n_entities == 0:
            return 0.0
        per_pair = np.count_nonzero(src ^ fol, axis=1) / n_entities
        return float(np.mean(per_pair))


@register_metric("ED_jaccard", category="metamorphic_sota")
class ExecutionJaccardDistance(BaseAdequacyMetric):
    """
    Coverage Jaccard distance between source and follow-up executions (set-based
    execution dissimilarity in the sense of [Cao13]).

    Per pair: d(t) = 1 - |Cov(t_a) ∩ Cov(t_b)| / |Cov(t_a) ∪ Cov(t_b)|  (0 if the union is empty).
    Suite score: mean of d(t) over the pairs in T. Independent of program size, unlike ED_manhattan.
    """

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        arms = get_arms(suite_indices, telemetry)
        if arms is None:
            return 0.0
        src, fol = arms
        inter = np.count_nonzero(src & fol, axis=1)
        union = np.count_nonzero(src | fol, axis=1)
        per_pair = np.where(union > 0, 1.0 - inter / np.maximum(union, 1), 0.0)
        return float(np.mean(per_pair))
