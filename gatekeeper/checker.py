"""
MTEval CI/CD Quality Gatekeeper enforcing dual coverage criteria.
"""

from typing import Dict, Any, NamedTuple

class GateResult(NamedTuple):
    passed: bool
    c_stmt: float
    c_diff: float
    noether_count: int
    reasons: list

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
    """
    reasons = []
    unique_patterns = set(noether_patterns)
    n_patterns = len(unique_patterns)

    if c_stmt < min_stmt:
        reasons.append(f"Statement coverage {c_stmt:.1%} is below required {min_stmt:.1%}")
    if c_diff < min_diff:
        reasons.append(f"Differential coverage {c_diff:.1%} is below required {min_diff:.1%} (Risk of Common Path Blindness)")
    if n_patterns < min_noether:
        reasons.append(f"Covered {n_patterns} Noether meta-patterns, below minimum {min_noether} required")

    passed = (len(reasons) == 0)
    return GateResult(
        passed=passed,
        c_stmt=c_stmt,
        c_diff=c_diff,
        noether_count=n_patterns,
        reasons=reasons
    )
