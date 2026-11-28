"""MC must equal the rule used by the authors' artifact (nus-test/metamorphic_coverage, diff_cov()).

The artifact turns each line's pair of hit counts into 1 when exactly one arm is non-zero and 0 otherwise,
then merges the pairs of a suite with gcovr (union) and reports the covered fraction.
"""

import numpy as np

from mteval.metrics import get_metric


def artifact_diff_cov(count_a: int, count_b: int) -> int:
    return 0 if (count_a and count_b) or (not count_a and not count_b) else 1


def test_mc_line_equals_artifact_rule_on_random_data():
    rng = np.random.default_rng(7)
    n_pairs, n_lines = 12, 40
    hits = rng.integers(0, 3, size=(n_pairs, 2, n_lines)) * (rng.random((n_pairs, 2, n_lines)) < 0.5)
    suite = np.array([0, 2, 3, 5, 9])
    covered = set()
    for p in suite:
        for line in range(n_lines):
            if artifact_diff_cov(int(hits[p, 0, line]), int(hits[p, 1, line])):
                covered.add(line)
    expected = len(covered) / n_lines
    assert get_metric("MC_line").compute(suite, {"lines": hits}) == expected
    assert get_metric("C_diff").compute(suite, {"lines": hits}) == expected
