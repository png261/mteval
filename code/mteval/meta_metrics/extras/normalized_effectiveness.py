"""Inozemtseva & Holmes (ICSE 2014) normalised effectiveness: mutants killed divided by mutants"""

from typing import Any, Mapping, Optional

import numpy as np


def normalized_effectiveness(killed, covered) -> float:
    """
    Inozemtseva & Holmes (ICSE 2014) normalised effectiveness: mutants killed divided by mutants
    the suite *covers* (depth rather than breadth). 0 if nothing is covered. ``covered`` must count only
    non-equivalent mutants (Inozemtseva & Holmes, Sec. 3.6); the caller is responsible for that.
    """
    covered = float(covered)
    return float(killed) / covered if covered > 0 else 0.0


def suite_normalized_effectiveness(suite_indices, telemetry: Mapping[str, Any], mutant_mask: Optional[Any] = None) -> float:
    """
    ``normalized_effectiveness`` of one suite, with the covered mutants counted from the data rather than estimated.

    A mutant is covered when its code line (``telemetry['mutant_line']``, a column of ``telemetry['lines']``) is
    executed by either side of a pair in the suite. A mutant the suite kills also counts as covered, since a kill
    needs the mutant to run; this covers mutants on lines that gcov does not report (declarations, macros).
    ``mutant_mask`` (bool, n_mutants) selects the mutants that count; the default is the valid mutants killed by
    some pair of the pool, the usual stand-in for "non-equivalent" (Inozemtseva & Holmes, Sec. 3.6).
    Returns NaN when ``kill_matrix``, ``lines`` or ``mutant_line`` is missing.
    """
    kill, lines, mline = (telemetry.get(k) for k in ("kill_matrix", "lines", "mutant_line"))
    if kill is None or lines is None or mline is None:
        return float("nan")
    kill = np.asarray(kill, bool)
    mline = np.asarray(mline)
    s = np.asarray(suite_indices, dtype=np.int64)
    if mutant_mask is None:
        mutant_mask = kill.any(axis=1)
        if telemetry.get("mutant_valid") is not None:
            mutant_mask = mutant_mask & np.asarray(telemetry["mutant_valid"], bool)
    mask = np.asarray(mutant_mask, bool)
    killed = kill[:, s].any(axis=1) if len(s) else np.zeros(len(kill), bool)
    hit = np.zeros(lines.shape[-1], bool)
    for p in s:
        hit |= (np.asarray(lines[p]) > 0).any(axis=0)
    covered = (mline >= 0) & hit[np.clip(mline, 0, None)]
    covered |= killed
    return normalized_effectiveness(int((killed & mask).sum()), int((covered & mask).sum()))
