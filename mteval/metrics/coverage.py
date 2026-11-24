"""
Structural code coverage criteria: line (statement), branch, function.

Suite-level coverage = fraction of program elements hit by at least one
execution (source OR follow-up) of any MG in the suite, i.e. the cumulative
coverage of running all pairs, as in standard MT evaluation.

Each granularity reads its own telemetry key (see ``_arms.py``):
    C_line / C_stmt -> telemetry["lines"]      (falls back to "elements")
    C_branch        -> telemetry["branches"]   (one column per branch outcome)
    C_func          -> telemetry["functions"]
A missing key yields NaN instead of silently reusing another granularity.
"""

from typing import Any, Dict

import numpy as np

from mteval.metrics._arms import get_arms
from mteval.metrics.base import BaseAdequacyMetric, register_metric


def structural_coverage(suite_indices: np.ndarray, telemetry: Dict[str, Any], key: str) -> float:
    arms = get_arms(telemetry, key, suite_indices)
    if arms is None:
        return float("nan")
    src, fol = arms
    if src.shape[1] == 0:
        return float("nan")
    hit = src > 0
    if fol is not None:
        hit = hit | (fol > 0)
    return float(np.mean(np.any(hit, axis=0)))


@register_metric("C_line", category="coverage")
@register_metric("C_stmt", category="coverage")
class StatementCoverage(BaseAdequacyMetric):
    """Line / statement coverage: |U_i Cov(t_src_i) ∪ Cov(t_fol_i)| / |Lines|."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        return structural_coverage(suite_indices, telemetry, "lines")


@register_metric("C_branch", category="coverage")
class BranchCoverage(BaseAdequacyMetric):
    """Branch coverage: fraction of branch outcomes (true/false arms, switch cases,
    loop enter/exit) taken by any execution in the suite."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        return structural_coverage(suite_indices, telemetry, "branches")


@register_metric("C_func", category="coverage")
class FunctionCoverage(BaseAdequacyMetric):
    """Function coverage: fraction of functions invoked at least once."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        return structural_coverage(suite_indices, telemetry, "functions")
