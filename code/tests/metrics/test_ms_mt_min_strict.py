"""MS_mt_min counts only strict kills (MR violation without crash/timeout) on the minimal mutants."""
import numpy as np

from mteval.metrics.fault.ms_mt_min import MinimalMTMutationScore


def _telemetry():
    # 3 mutants x 2 pairs; mutant 2 is "killed" only on crashed cells (kill_matrix, not strict)
    return {
        "kill_matrix": np.array([[1, 0], [0, 1], [1, 1]], dtype=bool),
        "kill_matrix_strict": np.array([[1, 0], [0, 1], [0, 0]], dtype=bool),
        "minimal_mask": np.array([True, True, True]),
        "mutant_valid": np.array([True, True, True]),
    }


def test_crash_only_kills_are_not_counted():
    m = MinimalMTMutationScore()
    assert m.compute(np.array([0, 1]), _telemetry()) == 2 / 3
    assert m.compute(np.array([0]), _telemetry()) == 1 / 3


def test_invalid_mutants_leave_the_denominator():
    tel = _telemetry()
    tel["mutant_valid"] = np.array([True, True, False])
    assert MinimalMTMutationScore().compute(np.array([0, 1]), tel) == 1.0


def test_undefined_without_minimal_set_or_strict_kills():
    m = MinimalMTMutationScore()
    assert np.isnan(m.compute(np.array([0]), {"kill_matrix_strict": np.zeros((2, 2), dtype=bool)}))
    assert np.isnan(m.compute(np.array([0]), {"minimal_mask": np.ones(2, dtype=bool)}))
