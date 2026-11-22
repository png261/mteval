"""
Unit tests for CI/CD Quality Gatekeeper.
"""

from mteval.gatekeeper.checker import check_adequacy_gate

def test_gatekeeper_pass():
    res = check_adequacy_gate(
        c_stmt=0.92,
        c_diff=0.75,
        noether_patterns=["m_mono", "m_conv", "m_rev"]
    )
    assert res.passed is True
    assert len(res.reasons) == 0

def test_gatekeeper_fail_common_path_blindness():
    # High statement coverage (99%) but low differential coverage (30%)
    res = check_adequacy_gate(
        c_stmt=0.99,
        c_diff=0.30,
        noether_patterns=["m_conv", "m_mono", "m_inv"]
    )
    assert res.passed is False
    assert any("Differential coverage" in r for r in res.reasons)

def test_gatekeeper_fail_low_noether_diversity():
    res = check_adequacy_gate(
        c_stmt=0.90,
        c_diff=0.80,
        noether_patterns=["m_conv"] # Only 1 pattern
    )
    assert res.passed is False
    assert any("Noether meta-patterns" in r for r in res.reasons)
