"""
MTEval CI/CD Quality Gatekeeper enforcing dual coverage criteria.
"""

import math
from typing import Iterable, List, NamedTuple, Set

from mteval.noether.patterns import NoetherPattern


class GateResult(NamedTuple):
    passed: bool
    c_stmt: float
    c_diff: float
    noether_count: int
    reasons: list
    min_stmt: float = 0.85
    min_diff: float = 0.70
    min_noether: int = 3


def normalize_patterns(patterns: Iterable) -> Set[NoetherPattern]:
    """Map pattern ids ('m_mono') or names ('MONOTONICITY') to NoetherPattern; reject unknown ones."""
    out: Set[NoetherPattern] = set()
    for p in patterns:
        try:
            out.add(NoetherPattern(p))
        except ValueError:
            try:
                out.add(NoetherPattern[str(p).upper()])
            except KeyError:
                valid = ", ".join(x.value for x in NoetherPattern)
                raise ValueError(f"Unknown Noether pattern {p!r}. Valid patterns: {valid}") from None
    return out


def _is_missing(v) -> bool:
    return v is None or (isinstance(v, float) and math.isnan(v))


def check_adequacy_gate(
    c_stmt: float,
    c_diff: float,
    noether_patterns: list,
    min_stmt: float = 0.85,
    min_diff: float = 0.70,
    min_noether: int = 3
) -> GateResult:
    """
    Evaluate whether a test suite passes the MTEval dual-gate acceptance criteria:
    Pass = (C_stmt >= min_stmt) AND (C_diff >= min_diff) AND (Distinct Noether Patterns >= min_noether)

    A coverage that could not be measured (NaN / None) fails the gate; it never passes silently.
    Noether patterns must be valid NoetherPattern ids (ValueError otherwise).
    """
    reasons: List[str] = []
    n_patterns = len(normalize_patterns(noether_patterns))

    if _is_missing(c_stmt):
        reasons.append("Statement coverage could not be measured (NaN)")
    elif c_stmt < min_stmt:
        reasons.append(f"Statement coverage {c_stmt:.1%} is below required {min_stmt:.1%}")
    if _is_missing(c_diff):
        reasons.append("Differential coverage could not be measured (NaN)")
    elif c_diff < min_diff:
        reasons.append(f"Differential coverage {c_diff:.1%} is below required {min_diff:.1%} (Risk of Common Path Blindness)")
    if n_patterns < min_noether:
        reasons.append(f"Covered {n_patterns} Noether meta-patterns, below minimum {min_noether} required")

    return GateResult(
        passed=(len(reasons) == 0),
        c_stmt=c_stmt,
        c_diff=c_diff,
        noether_count=n_patterns,
        reasons=reasons,
        min_stmt=min_stmt,
        min_diff=min_diff,
        min_noether=min_noether,
    )
