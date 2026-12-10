"""
Unit tests for the Test Adequacy Criteria, including C_diff_entropy.
"""

import unittest
import numpy as np
from mteval.metrics import StatementCoverage
from mteval.metrics import DifferentialCoverage
from mteval.metrics import InformationDiversity, CompositeAdequacy
from mteval.metrics import DifferentialEntropyMetric
from mteval.metrics import (
    FollowupGainMetric,
    CommonPathMetric,
    HitCountDifferentialMetric,
    RandomBaselineMetric,
)

class TestAdequacyMetrics(unittest.TestCase):
    def setUp(self):
        # 4 tests, 2 arms (src, fol), 5 blocks
        elements = np.zeros((4, 2, 5), dtype=int)
        # Test 0: Identical path (Common Path) -> diff = 0
        elements[0, 0, :] = [1, 1, 0, 0, 0]
        elements[0, 1, :] = [1, 1, 0, 0, 0]

        # Test 1: Differential path on block 2
        elements[1, 0, :] = [1, 1, 0, 0, 0]
        elements[1, 1, :] = [1, 1, 1, 0, 0] # block 2 covered by fol only!

        # Test 2: Differential path on block 3
        elements[2, 0, :] = [1, 0, 0, 1, 0] # block 3 covered by src only!
        elements[2, 1, :] = [1, 0, 0, 0, 0]

        # Test 3: Covers block 4
        elements[3, 0, :] = [1, 0, 0, 0, 1]
        elements[3, 1, :] = [1, 0, 0, 0, 1]

        self.telemetry = {"elements": elements}

    def test_statement_coverage(self):
        c_stmt = StatementCoverage().compute(np.array([0]), self.telemetry)
        # Test 0 covers blocks 0, 1 out of 5 -> 2/5 = 0.4
        self.assertTrue(np.isclose(c_stmt, 0.4))

        # Suite [0, 1, 2, 3] covers all 5 blocks -> 1.0
        c_stmt_all = StatementCoverage().compute(np.arange(4), self.telemetry)
        self.assertTrue(np.isclose(c_stmt_all, 1.0))

    def test_differential_coverage(self):
        # Test 0 has NO differential hits (both arms execute same path)
        c_diff_0 = DifferentialCoverage().compute(np.array([0]), self.telemetry)
        self.assertTrue(np.isclose(c_diff_0, 0.0)) # Demonstrates Common Path Blindness!

        # Test 1 exhibits differential hit on block 2 -> 1/5 = 0.2
        c_diff_1 = DifferentialCoverage().compute(np.array([1]), self.telemetry)
        self.assertTrue(np.isclose(c_diff_1, 0.2))

        # Suite [1, 2] triggers differential hits on block 2 and block 3 -> 2/5 = 0.4
        c_diff_1_2 = DifferentialCoverage().compute(np.array([1, 2]), self.telemetry)
        self.assertTrue(np.isclose(c_diff_1_2, 0.4))

    def test_information_diversity(self):
        d_info = InformationDiversity().compute(np.arange(4), self.telemetry)
        self.assertTrue(0.0 <= d_info <= 1.0)

    def test_composite_adequacy(self):
        a_comp = CompositeAdequacy().compute(np.array([0]), self.telemetry)
        # Since C_diff is 0, harmonic mean A_comp must be 0
        self.assertTrue(np.isclose(a_comp, 0.0))

        a_comp_all = CompositeAdequacy().compute(np.arange(4), self.telemetry)
        self.assertTrue(a_comp_all > 0.0)

    def test_differential_entropy_metric(self):
        # Test 0 has 0 differential hits -> C_diff_entropy must be 0
        c_ent_0 = DifferentialEntropyMetric().compute(np.array([0]), self.telemetry)
        self.assertTrue(np.isclose(c_ent_0, 0.0))

        # Suite [1, 2] has differential hits and positive entropy
        c_ent_1_2 = DifferentialEntropyMetric().compute(np.array([1, 2]), self.telemetry)
        self.assertTrue(0.0 < c_ent_1_2 <= 1.0)

    def test_followup_gain_metric(self):
        # Test 0: Identical paths -> 0 gain
        gain_0 = FollowupGainMetric().compute(np.array([0]), self.telemetry)
        self.assertTrue(np.isclose(gain_0, 0.0))

        # Test 1: fol visits block 2 that src didn't -> 1/5 = 0.2
        gain_1 = FollowupGainMetric().compute(np.array([1]), self.telemetry)
        self.assertTrue(np.isclose(gain_1, 0.2))

    def test_common_path_metric(self):
        # Test 0: blocks 0 and 1 visited by both -> 2/5 = 0.4
        comm_0 = CommonPathMetric().compute(np.array([0]), self.telemetry)
        self.assertTrue(np.isclose(comm_0, 0.4))

    def test_hit_count_differential_metric(self):
        # Test 0: identical counts -> 0 diff
        hit_0 = HitCountDifferentialMetric().compute(np.array([0]), self.telemetry)
        self.assertTrue(np.isclose(hit_0, 0.0))

        # Test 1: differs on block 2 -> 1/5 = 0.2
        hit_1 = HitCountDifferentialMetric().compute(np.array([1]), self.telemetry)
        self.assertTrue(np.isclose(hit_1, 0.2))

    def test_random_baseline_metric(self):
        # seeded uniform score: in [0, 1), reproducible, independent of index order
        rand_1 = RandomBaselineMetric().compute(np.array([0, 2]), self.telemetry)
        self.assertTrue(0.0 <= rand_1 < 1.0)
        self.assertEqual(rand_1, RandomBaselineMetric().compute(np.array([2, 0]), self.telemetry))

    def test_suite_size_metric(self):
        from mteval.metrics.baselines import SuiteSizeMetric
        # 1 test out of 4 -> 0.25 (the old C_random quantity)
        self.assertTrue(np.isclose(SuiteSizeMetric().compute(np.array([0]), self.telemetry), 0.25))


if __name__ == "__main__":
    unittest.main()
