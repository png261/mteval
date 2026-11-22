"""
Specification of the 5 Noether Meta-patterns for Metamorphic Testing.
"""

from enum import Enum
from typing import Dict, Any

class NoetherPattern(str, Enum):
    """The 5 Noether Meta-patterns grounded in mathematical symmetry."""
    MONOTONICITY = "m_mono"          # Monotonicity & order-cone bounds
    CONSERVATION = "m_conv"          # Invariant conservation & convergence
    INVARIANCE = "m_inv"            # Group invariance under coordinate/basis change
    ADJOINTNESS = "m_adj"           # Self-adjointness & duality
    REVERSIBILITY = "m_rev"         # Inversion symmetry & round-trip reversibility

NOETHER_DESCRIPTIONS: Dict[NoetherPattern, Dict[str, str]] = {
    NoetherPattern.MONOTONICITY: {
        "name": "Monotonicity & Order-cone Bounds",
        "formula": "x <= y ==> f(x) <= f(y) or f(x) in [L, U]",
        "failure_modes": "Asymptotic degradation, out-of-bounds clipping, numerical overflow."
    },
    NoetherPattern.CONSERVATION: {
        "name": "Conservation & Convergence Invariants",
        "formula": "||f(x)|| = ||x|| or ||r_k|| <= tau * ||r_0||",
        "failure_modes": "Energy leakage, solver divergence, numerical drift."
    },
    NoetherPattern.INVARIANCE: {
        "name": "Group Invariance under Transformations",
        "formula": "f(g(x)) = f(x) for all g in G",
        "failure_modes": "Permutation bugs, axis orientation bugs, memory layout dependence."
    },
    NoetherPattern.ADJOINTNESS: {
        "name": "Self-Adjointness & Duality",
        "formula": "<f(x), y> = <x, f*(y)>",
        "failure_modes": "Asymmetric matrix operators, conjugate transpose divergence."
    },
    NoetherPattern.REVERSIBILITY: {
        "name": "Inversion Symmetry & Round-Trip Reversibility",
        "formula": "f^(-1)(f(x)) = x (error < eps_mach)",
        "failure_modes": "Lossy transformations, roundoff accumulation, incorrect Jacobian."
    }
}
