import pytest


# --------------------------------------------------------------------- noether
def test_relative_tolerance_is_elementwise():
    from mteval.noether.validator import check_relative_tolerance
    ok, d = check_relative_tolerance([1e-9, 1000.0], [0.0, 1000.001], atol=1e-8, rtol=1e-5)
    assert ok and d == pytest.approx(1e-3, rel=1e-3)
    # a tiny element is not excused by a huge neighbour (the old global max-norm rtol allowed this)
    assert not check_relative_tolerance([1.0, 1e6], [2.0, 1e6])[0]
    assert check_relative_tolerance([], []) == (True, 0.0)
    with pytest.raises(ValueError):
        check_relative_tolerance([1.0], [1.0, 2.0])
