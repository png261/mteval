"""
Unit tests for the 7 Test Adequacy Criteria.
"""

import numpy as np
try:
    import pytest
    fixture_decorator = pytest.fixture
except ImportError:
    fixture_decorator = lambda f: f
from mteval.metrics.coverage import StatementCoverage, BranchCoverage, FunctionCoverage
from mteval.metrics.differential import DifferentialCoverage, PairCoverage, SubsumptionCoverage
from mteval.metrics.diversity import ExecutionDiversity, InformationDiversity, CompositeAdequacy

@fixture_decorator
def sample_telemetry():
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

    return {"elements": elements}

def test_statement_coverage(sample_telemetry):
    c_stmt = StatementCoverage().compute(np.array([0]), sample_telemetry)
    # Test 0 covers blocks 0, 1 out of 5 -> 2/5 = 0.4
    assert np.isclose(c_stmt, 0.4)

    # Suite [0, 1, 2, 3] covers all 5 blocks -> 1.0
    c_stmt_all = StatementCoverage().compute(np.arange(4), sample_telemetry)
    assert np.isclose(c_stmt_all, 1.0)

def test_differential_coverage(sample_telemetry):
    # Test 0 has NO differential hits (both arms execute same path)
    c_diff_0 = DifferentialCoverage().compute(np.array([0]), sample_telemetry)
    assert np.isclose(c_diff_0, 0.0) # Demonstrates Common Path Blindness!

    # Test 1 exhibits differential hit on block 2 -> 1/5 = 0.2
    c_diff_1 = DifferentialCoverage().compute(np.array([1]), sample_telemetry)
    assert np.isclose(c_diff_1, 0.2)

    # Suite [1, 2] triggers differential hits on block 2 and block 3 -> 2/5 = 0.4
    c_diff_1_2 = DifferentialCoverage().compute(np.array([1, 2]), sample_telemetry)
    assert np.isclose(c_diff_1_2, 0.4)

def test_information_diversity(sample_telemetry):
    d_info = InformationDiversity().compute(np.arange(4), sample_telemetry)
    assert 0.0 <= d_info <= 1.0

def test_composite_adequacy(sample_telemetry):
    a_comp = CompositeAdequacy().compute(np.array([0]), sample_telemetry)
    # Since C_diff is 0, harmonic mean A_comp must be 0
    assert np.isclose(a_comp, 0.0)

    a_comp_all = CompositeAdequacy().compute(np.arange(4), sample_telemetry)
    assert a_comp_all > 0.0
