"""
Structural code coverage criteria: line (statement), branch, function.

Suite-level coverage = fraction of program elements hit by at least one
execution (source OR follow-up) of any MG in the suite, i.e. the cumulative
coverage of running all pairs, as in standard MT evaluation.

Each granularity reads its own telemetry key (see ``_arms.py``):
    C_line / C_stmt -> telemetry["lines"]      (falls back to "elements")
    C_branch        -> telemetry["branches"]   (one column per branch outcome)
    C_func          -> telemetry["functions"]
If "branches" / "functions" are missing but the legacy "elements" array exists (every
dataset loaded through ``telemetry/reader.py``), C_branch / C_func fall back to the
original MTEval formulas on "elements" (with a one-time warning) so that published
results stay reproducible. Those legacy values are approximations computed from
line-level data, not true branch / function coverage.
"""

from typing import Any, Dict

import numpy as np

from mteval.metrics._arms import _warn_once, get_arms, raw_array, take_rows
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
        if _use_legacy(telemetry, "branches"):
            return _legacy_branch(suite_indices, telemetry)
        return structural_coverage(suite_indices, telemetry, "branches")


@register_metric("C_func", category="coverage")
class FunctionCoverage(BaseAdequacyMetric):
    """Function coverage: fraction of functions invoked at least once."""

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        if _use_legacy(telemetry, "functions"):
            return _legacy_func(suite_indices, telemetry)
        return structural_coverage(suite_indices, telemetry, "functions")


# ------------------------------------------------------------- legacy fallback
def _use_legacy(telemetry: Dict[str, Any], key: str) -> bool:
    if raw_array(telemetry, key) is not None or raw_array(telemetry, "elements") is None:
        return False
    _warn_once(f"telemetry has no '{key}' data; using the legacy MTEval approximation "
               f"on 'elements' (line-level data) for reproducibility")
    return True


def _legacy_select(suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> np.ndarray:
    return take_rows(raw_array(telemetry, "elements"), suite_indices)


def _legacy_branch(suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
    """Original MTEval C_branch on 'elements' (same formula as the pre-refactor code)."""
    selected = _legacy_select(suite_indices, telemetry)
    if selected.ndim == 3 and selected.shape[1] >= 2:
        arm_a = np.any(selected[:, 0, :] > 0, axis=0).astype(int)
        arm_b = np.any(selected[:, 1, :] > 0, axis=0).astype(int)
        return float(np.sum(arm_a + arm_b) / (2 * selected.shape[2]))
    if selected.ndim > 2:
        selected = selected.reshape(len(suite_indices), -1)
    return float(np.mean(np.any(selected > 0, axis=0)))


def _legacy_func(suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
    """Original MTEval C_func on 'elements' (same formula as the pre-refactor code)."""
    selected = _legacy_select(suite_indices, telemetry)
    if selected.ndim > 2:
        selected = selected.reshape(len(suite_indices), -1)
    return float(np.mean(np.any(selected > 0, axis=0)))
