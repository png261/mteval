"""
MT-aware mutation score criteria.

A mutant is killed by a metamorphic test pair when executing the pair on the mutant
violates the pair's metamorphic relation (the MR is the oracle). Crashes and timeouts
can optionally be counted as kills, since they are observable without an oracle.

Required telemetry (injected by ``Subject`` from mutants_all.json / mutants.json):
  - ``kill_matrix``  bool (n_mutants, n_pairs): MR violated on the mutant.
  - ``crash_matrix`` bool (n_mutants, n_pairs): crash / timeout on the mutant (optional).
  - ``mutant_valid`` bool (n_mutants,): mutant compiled and was executed (optional).
  - ``minimal_mask`` bool (n_mutants,): minimal mutants from mutant_subsumption.json (optional).
  - ``mutant_ids``   array (n_mutants,) of identifiers (optional, for reports).
  - ``mr_ids``       array (n_pairs,) MR label of each pair (optional, for reports).
  - ``ground_truth_pairs`` bool (n_pairs,): False for pairs whose kills the paper's ground truth leaves out (optional).

References:
  - Y. Jia, M. Harman. "An Analysis and Survey of the Development of Mutation Testing". TSE 2011.
  - P. Ammann, M. E. Delamaro, J. Offutt. "Establishing Theoretical Minimal Sets of Mutants". ICST 2014.
  - M. Papadakis et al. "Threats to the Validity of Mutation-Based Test Assessment". ISSTA 2016.
  - Mull: https://github.com/mull-project/mull (mutant generation / execution).
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np


def detection_matrix(telemetry: Dict[str, Any], include_crashes: bool = False) -> Optional[np.ndarray]:
    """Return bool (n_mutants, n_pairs): pair detects mutant. None when no mutation data exists."""
    kill = telemetry.get("kill_matrix")
    if kill is None:
        return None
    kill = np.asarray(kill, dtype=bool)
    if include_crashes and telemetry.get("crash_matrix") is not None:
        kill = kill | np.asarray(telemetry["crash_matrix"], dtype=bool)
    return kill


def drop_excluded_pairs(matrix: np.ndarray, telemetry: Dict[str, Any]) -> np.ndarray:
    """(n_mutants, n_pairs) matrix without the kills of the pairs the ground truth leaves out (Z3: SAE)."""
    keep = telemetry.get("ground_truth_pairs")
    return matrix if keep is None else matrix & np.asarray(keep, dtype=bool)[None, :]


def valid_mask(telemetry: Dict[str, Any], n_mutants: int) -> np.ndarray:
    valid = telemetry.get("mutant_valid")
    return np.ones(n_mutants, dtype=bool) if valid is None else np.asarray(valid, dtype=bool)


def _suite_detection(
    suite_indices: np.ndarray, telemetry: Dict[str, Any], include_crashes: bool
) -> Optional[Tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Return (det_pool, killed_by_suite, valid) or None."""
    det = detection_matrix(telemetry, include_crashes)
    if det is None or det.shape[0] == 0:
        return None
    suite = np.asarray(suite_indices, dtype=int)
    killed = np.asarray(det[:, suite].any(axis=1)) if len(suite) else np.zeros(det.shape[0], dtype=bool)
    return det, killed, valid_mask(telemetry, det.shape[0])


def mutant_kill_report(
    telemetry: Dict[str, Any],
    suite_indices: Optional[np.ndarray] = None,
    include_crashes: bool = False,
) -> List[Dict[str, Any]]:
    """
    Per-mutant killed / survived report for a suite (default: the whole pool).

    Each entry: mutant_id, status ('killed' = MR violated | 'crashed' = only crashes or
    timeouts | 'survived' | 'invalid'), killing_pairs,
    killing_mrs (when mr_ids is available).
    """
    det = detection_matrix(telemetry, include_crashes)
    if det is None:
        return []
    n_mut, n_pool = det.shape
    suite = np.arange(n_pool) if suite_indices is None else np.asarray(suite_indices, dtype=int)
    valid = valid_mask(telemetry, n_mut)
    ids = telemetry.get("mutant_ids")
    mr_ids = telemetry.get("mr_ids")
    crash = telemetry.get("crash_matrix")
    report = []
    for m in range(n_mut):
        pairs = suite[det[m, suite]].tolist()
        crashed = crash is not None and bool(np.asarray(crash)[m, suite].any())
        if not valid[m]:
            status = "invalid"
        elif pairs:
            status = "killed"
        else:
            status = "crashed" if crashed else "survived"
        entry = {
            "mutant_id": str(ids[m]) if ids is not None else str(m),
            "status": status,
            "killing_pairs": pairs,
        }
        if mr_ids is not None:
            entry["killing_mrs"] = sorted({str(mr_ids[p]) for p in pairs})
        report.append(entry)
    return report
