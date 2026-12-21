import numpy as np
import pytest
from scipy import stats

from mteval.meta_metrics.decision.concordance_ratio import concordance_ratio


@pytest.mark.parametrize("n,ties", [(10, False), (60, True), (120, True)])
def test_matches_scipy_somersd(n, ties):
    rng = np.random.default_rng(n)
    s, f = rng.normal(size=n), rng.normal(size=n)
    if ties:
        s, f = np.round(s), np.round(f)
    expected = (1 + stats.somersd(s, f).statistic) / 2
    assert concordance_ratio(s, f) == pytest.approx(expected, abs=1e-12)
