"""
Unit tests for CI/CD Quality Gatekeeper.
"""

from mteval.gatekeeper.checker import check_adequacy_gate
import pytest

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


# ------------------------------------------------------------------ gatekeeper
def test_gate_fails_on_nan_and_unknown_patterns():
    from mteval.gatekeeper.checker import check_adequacy_gate
    pats = ["m_mono", "m_conv", "m_inv"]
    res = check_adequacy_gate(float("nan"), float("nan"), pats)
    assert not res.passed and len(res.reasons) == 2
    with pytest.raises(ValueError, match="Unknown Noether pattern"):
        check_adequacy_gate(0.9, 0.9, ["a", "b", "c"])
    # names and ids both accepted, duplicates collapse
    assert check_adequacy_gate(0.9, 0.9, ["MONOTONICITY", "m_mono", "m_inv", "m_adj"]).noether_count == 3


def test_pr_comment_uses_the_thresholds_of_the_run():
    from mteval.gatekeeper.checker import check_adequacy_gate
    from mteval.gatekeeper.sarif import generate_pr_comment_markdown
    res = check_adequacy_gate(0.60, 0.50, ["m_mono", "m_inv", "m_adj"], min_stmt=0.5, min_diff=0.4)
    assert res.passed
    md = generate_pr_comment_markdown(res)
    assert "50.0" in md and "85.0" not in md and "❌" not in md


def test_gatekeeper_cli_rejects_unknown_pattern():
    from typer.testing import CliRunner
    from mteval.cli import app
    r = CliRunner().invoke(app, ["gatekeeper", "--stmt", "0.9", "--diff", "0.9",
                                 "--noether", "x", "--noether", "y", "--noether", "z"])
    assert r.exit_code == 2
