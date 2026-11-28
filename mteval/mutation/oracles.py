"""
MR output oracles: decide whether a metamorphic relation holds between the outputs of the
source and follow-up executions. Each oracle returns True when the relation holds.
"""
import math
import re
from collections import Counter
from typing import Callable, Dict

Oracle = Callable[[str, str], bool]

_NUM = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?|[-+]?(?:inf|nan)", re.IGNORECASE)


def equal(out_src: str, out_fol: str) -> bool:
    """Outputs identical after stripping trailing whitespace (e.g. NoREC count equality)."""
    return out_src.rstrip() == out_fol.rstrip()


def equal_unordered_lines(out_src: str, out_fol: str) -> bool:
    """Same multiset of output lines, order ignored (e.g. TLP union vs. original result set)."""
    return Counter(out_src.strip().splitlines()) == Counter(out_fol.strip().splitlines())


def make_numeric_close(rtol: float = 1e-6, atol: float = 1e-9) -> Oracle:
    """All numbers in both outputs agree pairwise within tolerance (numerical MRs)."""
    def oracle(out_src: str, out_fol: str) -> bool:
        a = [float(x) for x in _NUM.findall(out_src)]
        b = [float(x) for x in _NUM.findall(out_fol)]
        if len(a) != len(b):
            return False
        # math.isclose: |x-y| <= max(rtol*max(|x|,|y|), atol); inf only equals the same inf
        return all((math.isnan(x) and math.isnan(y)) or math.isclose(x, y, rel_tol=rtol, abs_tol=atol)
                   for x, y in zip(a, b))
    return oracle


ORACLES: Dict[str, Oracle] = {
    "equal": equal,
    "equal_unordered_lines": equal_unordered_lines,
    "numeric_close": make_numeric_close(),
}


def get_oracle(name_or_callable) -> Oracle:
    if callable(name_or_callable):
        return name_or_callable
    if name_or_callable not in ORACLES:
        raise KeyError(f"Unknown oracle '{name_or_callable}'. Available: {sorted(ORACLES)}")
    return ORACLES[name_or_callable]
