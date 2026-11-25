"""The distance-based metrics must stay usable on suites of a few thousand pairs."""

import time

import numpy as np

from mteval.metrics import get_metric


def test_pairwise_metrics_scale_to_thousands_of_pairs():
    rng = np.random.default_rng(0)
    n = 3000
    tele = {"lines": (rng.random((n, 2, 200)) < 0.3).astype(np.int64)}
    suite = np.arange(n)
    start = time.time()
    for name in ("MC_line", "ED_jaccard", "ED_cosine", "SCMD", "SFHD"):
        get_metric(name).compute(suite, tele)
    assert time.time() - start < 30
