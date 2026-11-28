import json, math
import numpy as np
import pytest

import mteval.metrics as cov  # the public namespace exports every metric class
import mteval.metrics as mc
import mteval.metrics as kmr
import mteval.metrics as diff
import mteval.metrics.base as base
import mteval.metrics.distance._distances as ed


def M(name):
    """Metric class by registered name, without depending on base.py's registry name."""
    return base.METRIC_REGISTRY[name]


def registry():
    for attr, v in vars(base).items():
        if not attr.startswith("__") and isinstance(v, dict) and "C_line" in v:
            return v
    return None


def T(**kw):
    return dict(kw)


# ---------------------------------------------------------------- coverage
def test_structural_coverage_union_of_arms():
    lines = np.array([[[1, 0, 0, 0], [0, 1, 0, 0]],
                      [[1, 0, 0, 0], [1, 0, 0, 0]]])
    t = T(lines=lines, branches=lines[:, :, :2], functions=lines[:, :, :1])
    assert cov.StatementCoverage().compute(np.array([0, 1]), t) == 0.5
    assert cov.StatementCoverage().compute(np.array([1]), t) == 0.25
    assert cov.BranchCoverage().compute(np.array([0]), t) == 1.0
    assert cov.FunctionCoverage().compute(np.array([0]), t) == 1.0


def test_missing_granularity_is_nan_not_reused():
    import mteval.metrics._common as arms
    arms._warned.clear()  # warnings are emitted once per process; reset for this test
    t = T(elements=np.ones((2, 2, 3)))
    assert cov.StatementCoverage().compute(np.array([0]), t) == 1.0  # legacy fallback
    # C_branch / C_func keep the legacy MTEval formula on "elements" (reproducibility),
    # but the new branch-level metrics never reuse line data:
    with pytest.warns(RuntimeWarning):
        assert cov.BranchCoverage().compute(np.array([0]), t) == 1.0
    with pytest.warns(RuntimeWarning):
        assert math.isnan(mc.MetamorphicBranchCoverage().compute(np.array([0]), t))


# ---------------------------------------------------------------------- MC
def test_mc_paper_listing_style():
    # pair 1 differs on {3}, pair 2 differs on {5}; both cover {2,4,6,7} commonly
    # elements = lines 2..7 -> idx 0..5
    p1 = [[1, 1, 1, 0, 1, 1], [1, 0, 1, 0, 1, 1]]
    p2 = [[1, 0, 1, 1, 1, 1], [1, 0, 1, 0, 1, 1]]
    t = T(lines=np.array([p1, p2]))
    m = mc.MetamorphicLineCoverage()
    assert m.covered_count(np.array([0, 1]), t) == 2          # {3, 5}
    assert m.compute(np.array([0, 1]), t) == pytest.approx(2 / 6)
    # identical to legacy C_diff on the same data
    t2 = T(elements=t["lines"])
    assert diff.DifferentialCoverage().compute(np.array([0, 1]), t2) == pytest.approx(2 / 6)


def test_mc_random_vs_set_definition():
    rng = np.random.default_rng(0)
    arr = rng.integers(0, 3, size=(30, 2, 40)) * (rng.random((30, 2, 40)) < 0.3)
    t = T(lines=arr)
    idx = rng.choice(30, 12, replace=False)
    want = set()
    for i in idx:
        a = set(np.flatnonzero(arr[i, 0])); b = set(np.flatnonzero(arr[i, 1]))
        want |= a ^ b
    assert mc.MetamorphicLineCoverage().compute(idx, t) == pytest.approx(len(want) / 40)


# --------------------------------------------------------------------- kMR
def _paper_like():
    # 4 source inputs x 8 statements; Coop as in Fu et al. example
    cover = {0: [0, 1, 4], 1: [0, 3, 6], 2: [1, 2, 4], 3: [2, 4, 5, 6]}
    coop = [(0, "MR1"), (1, "MR2"), (2, "MR3"), (2, "MR4"), (3, "MR4"), (3, "MR5")]
    rows, sids, mrs = [], [], []
    for s, m in coop:
        r = np.zeros((2, 8), int); r[0, cover[s]] = 1; r[1, :] = 1  # follow-up arm ignored
        rows.append(r); sids.append(s); mrs.append(m)
    return T(lines=np.array(rows), source_ids=np.array(sids), mr_ids=np.array(mrs)), cover


def brute_kmr(cover, coop, k, n_e):
    nmr = {s: len({m for ss, m in coop if ss == s}) for s in cover}
    total = 0.0
    for r in range(n_e):
        cands = [min(nmr[s] / k, 1) for s in cover if r in cover[s]]
        total += max(cands) if cands else 0
    return total / n_e


def test_kmr_matches_definition():
    t, cover = _paper_like()
    coop = list(zip(t["source_ids"], t["mr_ids"]))
    idx = np.arange(len(coop))
    a3 = kmr.KMRAdequacy(k=3).compute(idx, t)
    # s0:{t0,t1}->1/3, s1:{t0,t2}->2/3, s2:{t2,t3}->2/3, s3:{t1}->1/3,
    # s4:{t0,t2,t3}->2/3, s5:{t3}->2/3, s6:{t1,t3}->2/3, s7:{}->0  => 4/8
    assert a3 == pytest.approx(0.5)
    assert a3 == pytest.approx(brute_kmr(cover, coop, 3, 8))
    assert kmr.KMRAdequacy(k=2).compute(idx, t) == pytest.approx(brute_kmr(cover, coop, 2, 8))
    # criterion satisfaction at k=2: statements covered by t2 or t3 -> s1,s2,s4,s5,s6
    assert kmr.KMRCoverage(k=2).compute(idx, t) == pytest.approx(5 / 8)
    # k=1 adequacy == source-input statement coverage (7/8)
    assert M("A_kMR1_line")().compute(idx, t) == pytest.approx(7 / 8)


def test_kmr_respects_evaluated_mask_and_subsuite():
    t, cover = _paper_like()
    t["mr_evaluated"] = np.array([1, 1, 1, 0, 1, 1], bool)  # t2's MR4 check crashed
    coop = [c for c, e in zip(zip(t["source_ids"], t["mr_ids"]), t["mr_evaluated"]) if e]
    assert kmr.KMRAdequacy(k=3).compute(np.arange(6), t) == pytest.approx(brute_kmr(cover, coop, 3, 8))
    sub = np.array([4, 5])  # only t3's rows
    assert kmr.KMRAdequacy(k=2).compute(sub, t) == pytest.approx(4 / 8)


# ---------------------------------------------------------- exec distance
def brute_lev(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]


def test_levenshtein_numpy_matches_bruteforce():
    rng = np.random.default_rng(1)
    for _ in range(200):
        a = rng.integers(0, 4, rng.integers(0, 15)); b = rng.integers(0, 4, rng.integers(0, 15))
        assert ed.levenshtein(a, b) == brute_lev(list(a), list(b))


def test_vector_distances():
    src = np.array([[1, 1, 0, 0], [2, 0, 0, 0], [0, 0, 0, 0]])
    fol = np.array([[1, 0, 1, 0], [2, 0, 0, 0], [0, 0, 0, 0]])
    assert ed.jaccard_distance(src, fol).tolist() == pytest.approx([2 / 3, 0, 0])
    assert ed.cosine_distance(src, fol)[1] == pytest.approx(0)
    assert ed.cosine_distance(src, fol)[0] == pytest.approx(0.5)
    assert ed.weighted_jaccard_distance(src, fol)[0] == pytest.approx(2 / 3)


def test_ed_metrics_suite_mean_max_and_cache():
    lines = np.array([[[1, 1, 0], [1, 1, 0]], [[1, 0, 0], [0, 1, 0]]])
    traces = [([0, 1, 0, 1], [0, 1, 0, 1]), ([0, 0, 2], [1, 2])]
    t = T(lines=lines, traces=traces)
    assert M("ED_jaccard")().compute(np.array([0, 1]), t) == pytest.approx(0.5)
    assert M("ED_jaccard_max")().compute(np.array([0, 1]), t) == pytest.approx(1.0)
    assert M("ED_edit")().compute(np.array([1]), t) == pytest.approx(2 / 3)
    assert "ed::edit::lines" in t["_mteval_cache"]


# ------------------------------------------------------- python tracer E2E
def test_py_tracer_end_to_end():
    import toy_sut
    from mteval.telemetry.py_tracer import PyTracer, MG
    tr = PyTracer([toy_sut])
    lines = {l for _, l in tr.line_keys}
    assert lines == {2, 3, 5, 6, 7, 8, 9, 13, 17}
    br = {(a, b) for _, a, b in tr.branch_keys}
    assert br == {(2, 3), (2, 5), (7, 8), (7, 9)}
    mgs = [
        MG("MR_neg", 0, lambda: toy_sut.classify(3), lambda: toy_sut.classify(-3),
           relation=lambda a, b: a[1] == b[1]),
        MG("MR_same", 0, lambda: toy_sut.classify(3), lambda: toy_sut.classify(3),
           relation=lambda a, b: a == b),
        MG("MR_crash", 1, lambda: toy_sut.classify(0), lambda: toy_sut.classify("x")),
    ]
    t = tr.collect(mgs)
    assert t["lines"].shape == (3, 2, 9)
    assert t["mr_evaluated"].tolist() == [True, True, False]
    assert t["mr_passed"].tolist() == [True, True, None]
    li = {k[1]: i for i, k in enumerate(tr.line_keys)}
    assert t["lines"][0, 0, li[8]] == 3          # loop body 3 times
    # C_branch: MG0 takes (2,3),(2,5),(7,8),(7,9) -> 1.0
    assert cov.BranchCoverage().compute(np.array([0]), t) == 1.0
    assert cov.FunctionCoverage().compute(np.array([0]), t) == pytest.approx(1 / 3)
    # MC line for MG0: lines 3 and 5 differ -> 2/9; MG1 identical -> 0
    assert mc.MetamorphicLineCoverage().compute(np.array([0]), t) == pytest.approx(2 / 9)
    assert mc.MetamorphicLineCoverage().compute(np.array([1]), t) == 0.0
    assert mc.MetamorphicBranchCoverage().compute(np.array([0]), t) == pytest.approx(2 / 4)
    assert M("ED_edit")().compute(np.array([1]), t) == 0.0
    assert M("ED_edit")().compute(np.array([0]), t) > 0
    # source 0 has 2 evaluated MRs, source 1 has 0
    assert kmr.KMRCoverage(k=2).compute(np.arange(3), t) > 0


# ----------------------------------------------------------- gcovr adapter
def test_gcovr_adapter(tmp_path):
    from mteval.telemetry.gcovr_adapter import build_telemetry

    def rep(name, counts, br, fn):
        doc = {"gcovr/format_version": "0.6", "files": [{"file": "a.c",
               "lines": [{"line_number": n, "count": c,
                          "branches": [{"count": x} for x in br.get(n, [])]}
                         for n, c in counts.items()],
               "functions": [{"name": "f", "lineno": 1, "execution_count": fn}]}]}
        p = tmp_path / name; p.write_text(json.dumps(doc)); return str(p)

    s = rep("s.json", {2: 1, 3: 1, 4: 0}, {2: [1, 0]}, 1)
    f = rep("f.json", {2: 1, 3: 0, 4: 1}, {2: [0, 1]}, 1)
    t = build_telemetry([{"mr_id": "MR1", "source": s, "followup": f}])
    assert t["lines"].shape == (1, 2, 3)
    assert mc.MetamorphicLineCoverage().compute(np.array([0]), t) == pytest.approx(2 / 3)
    assert mc.MetamorphicBranchCoverage().compute(np.array([0]), t) == 1.0
    assert mc.MetamorphicFunctionCoverage().compute(np.array([0]), t) == 0.0
    assert cov.StatementCoverage().compute(np.array([0]), t) == 1.0


def test_registry_names():
    reg = registry()
    if reg is None:
        pytest.skip("could not locate the metric registry dict in base.py")
    for n in ["C_line", "C_stmt", "C_branch", "C_func", "MC", "MC_line", "MC_branch", "MC_func",
              "A_kMR3_line", "C_kMR2_branch", "ED_jaccard", "ED_weighted", "ED_cosine", "ED_edit"]:
        assert n in reg, n


class _LazyNoIter:
    """Mimics mteval.telemetry.reader.LazyElementsArray: int indexing never raises
    IndexError, so np.asarray(obj) would loop forever."""
    def __init__(self, dense):
        self._d, self.shape, self.ndim = dense, dense.shape, dense.ndim
    def __len__(self):
        return self.shape[0]
    def __getitem__(self, idx):
        if isinstance(idx, (int, np.integer)):
            return self._d[int(idx) % self.shape[0]]
        return self._d[np.asarray(idx)]


def test_lazy_elements_never_fully_materialized():
    rng = np.random.default_rng(3)
    dense = (rng.random((40, 2, 50)) < .2).astype(np.uint8)
    lazy = {"elements": _LazyNoIter(dense)}
    ref = {"elements": dense}
    idx = rng.choice(40, 15, replace=False)
    for m in (cov.StatementCoverage(), mc.MetamorphicLineCoverage(),
              M("ED_jaccard")(), M("ED_cosine")(), M("ED_weighted")()):
        assert m.compute(idx, lazy) == pytest.approx(m.compute(idx, ref))
    lazy["mr_ids"] = ref["mr_ids"] = rng.integers(0, 3, 40)
    lazy["source_ids"] = ref["source_ids"] = rng.integers(0, 12, 40)
    assert kmr.KMRAdequacy(k=2).compute(idx, lazy) == pytest.approx(kmr.KMRAdequacy(k=2).compute(idx, ref))
    assert cov.StatementCoverage().compute(np.array([], int), lazy) == 0.0


def test_old_metrics_survive_empty_suite():
    from mteval.metrics.diversity import InformationDiversity, CompositeAdequacy
    t = T(elements=np.ones((3, 2, 4), np.uint8))
    assert InformationDiversity().compute(np.array([], int), t) == 0.0
    assert CompositeAdequacy().compute(np.array([], int), t) == 0.0


def test_kmr_beyond_one_is_undefined_without_source_ids():
    t = T(elements=np.ones((4, 2, 3), np.uint8))
    t["mr_ids"] = np.array(["a", "b", "a", "b"])
    idx = np.arange(4)
    assert not np.isnan(kmr.KMRAdequacy(k=1).compute(idx, t))
    assert np.isnan(kmr.KMRAdequacy(k=2).compute(idx, t))   # one source per row: constant 1/k of k=1
    t["source_ids"] = np.array([0, 0, 1, 1])
    assert kmr.KMRAdequacy(k=2).compute(idx, t) == pytest.approx(1.0)
