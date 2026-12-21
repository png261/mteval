"""TSDm (Feldt et al.), TD_tfidf / TD_lexical (Giramata et al.), MTcov (provisional) and the input loader."""

import zlib

import numpy as np
import pytest

from mteval.core.inputs import load_pair_inputs
from mteval.metrics import get_metric
from mteval.metrics.diversity.text_div import lexical_diversity, tfidf_cosine_distance
from mteval.metrics.diversity.tsdm import clen, ncdl


def C(s: bytes) -> int:
    return len(zlib.compress(s, 9))


# ---------------------------------------------------------------- TSDm
def test_ncdl_two_elements_is_pairwise_ncd_without_header():
    x, y = b"SELECT a FROM t WHERE x > 1", b"SELECT b, c FROM u ORDER BY 2"
    expected = (C(x + y) - min(C(x), C(y))) / max(C(x), C(y))
    assert ncdl([x, y]) == pytest.approx(expected)


def test_ncdl_singleton_and_empty_are_zero():
    assert ncdl([]) == 0.0 and ncdl([b"abc"]) == 0.0


def test_ncdl_follows_the_greedy_removal_of_the_original():
    xs = [b"aaaaaaaaaaaaaaaa", b"aaaaaaaaaaaaaaab", b"qwertyuiopasdfgh", b"zxcvbnm1234567890"]
    # reference: the loop of InfoTheory.jl's ncdl written out directly
    sel, best = list(range(len(xs))), -10.0
    while len(sel) >= 2:
        minus = {i: C(b"".join(xs[j] for j in sel if j != i)) for i in sel}
        largest = max(sel, key=lambda i: (minus[i], -sel.index(i)))
        ncd1 = (C(b"".join(xs[j] for j in sel)) - min(C(xs[j]) for j in sel)) / minus[largest]
        best = max(best, ncd1)
        sel.remove(largest)
    assert ncdl(xs) == pytest.approx(best)


def test_tsdm_ranks_diverse_suites_higher():
    rng = np.random.default_rng(0)
    same = [("SELECT 1 FROM t", "SELECT 1 FROM t")] * 6
    rand = ["".join(rng.choice(list("abcdefghij0123456789 "), 40)) for _ in range(12)]
    tel = {"inputs": same + list(zip(rand[::2], rand[1::2]))}
    assert get_metric("TSDm").compute(np.arange(6, 12), tel) > get_metric("TSDm").compute(np.arange(0, 6), tel)
    assert clen(b"x") > 0


def test_input_metrics_return_nan_without_inputs():
    for name in ("TSDm", "TD_tfidf", "TD_lexical"):
        assert np.isnan(get_metric(name).compute(np.arange(2), {"lines": np.zeros((2, 2, 3))}))


# ---------------------------------------------------------------- text diversity
def test_tfidf_distance_known_values():
    assert tfidf_cosine_distance("select a from t", "select a from t") == pytest.approx(0.0)
    assert tfidf_cosine_distance("alpha beta", "gamma delta") == pytest.approx(1.0)
    assert tfidf_cosine_distance("", "") == 0.0 and tfidf_cosine_distance("abc", "") == 1.0
    # sklearn TfidfVectorizer().fit_transform([a, b]) + cosine_similarity gives 0.4202... for this pair
    a, b = "the cat sat on the mat", "the dog sat on the log"
    shared_idf, own_idf = 1.0, np.log(3 / 2) + 1
    va = {"the": 2 * shared_idf, "sat": shared_idf, "on": shared_idf, "cat": own_idf, "mat": own_idf}
    vb = {"the": 2 * shared_idf, "sat": shared_idf, "on": shared_idf, "dog": own_idf, "log": own_idf}
    dot = sum(va[t] * vb.get(t, 0) for t in va)
    cos = dot / (np.linalg.norm(list(va.values())) * np.linalg.norm(list(vb.values())))
    assert tfidf_cosine_distance(a, b) == pytest.approx(1 - cos)


def test_lexical_diversity_is_unique_over_total():
    assert lexical_diversity("select a from t", "select b from u") == pytest.approx(2 / 4)  # 1-char tokens dropped
    assert lexical_diversity("select x1 from t1", "select x2 from t2") == pytest.approx(6 / 8)
    assert lexical_diversity("", "") == 0.0


def test_text_diversity_suite_score_is_mean_over_pairs():
    tel = {"inputs": [("aa bb", "aa bb"), ("aa bb", "cc dd")]}
    assert get_metric("TD_tfidf").compute(np.array([0, 1]), tel) == pytest.approx(0.5)


# ---------------------------------------------------------------- MTcov (provisional)
def test_mtcov_geometric_mean_over_mrs_and_zero_for_missing_mr():
    lines = np.zeros((3, 2, 4))
    lines[0, 0, [0, 1]] = 1          # MR x: lines 0,1 -> 0.5
    lines[1, 1, [0, 1, 2, 3]] = 1    # MR y: all lines -> 1.0
    tel = {"lines": lines, "mr_ids": np.array(["x", "y", "z"])}
    assert get_metric("MTcov").compute(np.array([0, 1]), tel) == 0.0   # MR z absent
    tel["mr_ids"] = np.array(["x", "y", "y"])
    assert get_metric("MTcov").compute(np.array([0, 1]), tel) == pytest.approx(np.sqrt(0.5 * 1.0))


# ---------------------------------------------------------------- input loader
def test_load_pair_inputs_resolves_all_three_package_formats(tmp_path):
    (tmp_path / "sql" / "a").mkdir(parents=True)
    (tmp_path / "sql" / "a" / "1.sql").write_text("SELECT 1;")
    (tmp_path / "sql" / "a" / "2.sql").write_text("SELECT 2;")
    (tmp_path / "fu").mkdir()
    (tmp_path / "fu" / "mr1_t3").write_text("follow-up stdin")
    (tmp_path / "sir" / "prog" / "inputs" / "dir").mkdir(parents=True)
    (tmp_path / "sir" / "prog" / "inputs" / "dir" / "t3").write_text("source stdin")
    pairs = [
        {"id": 0, "a": [958, 1, 0], "b": [958, 0, 1]},
        {"id": 1, "a": "sql/a/1.sql", "b": "sql/a/2.sql"},
        {"id": 2, "a": {"args": ["-x"], "stdin": "inputs:dir/t3"}, "b": {"args": ["-y"], "stdin": "fu:mr1_t3"}},
    ]
    out = load_pair_inputs(tmp_path, pairs, 3)
    assert out == [("958 1 0", "958 0 1"), ("SELECT 1;", "SELECT 2;"), ("-x\nsource stdin", "-y\nfollow-up stdin")]


def test_load_pair_inputs_drops_the_setup_shared_by_every_file_input(tmp_path):
    setup = "CREATE TABLE t0(c0);\nINSERT INTO t0 VALUES (1);\n"
    for name, q in [("a1", "SELECT 1;"), ("b1", "SELECT 10;"), ("a2", "SELECT c0 FROM t0;"), ("b2", "SELECT 2;")]:
        (tmp_path / f"{name}.sql").write_text(setup + q)
    pairs = [{"id": 0, "a": "a1.sql", "b": "b1.sql"}, {"id": 1, "a": "a2.sql", "b": "b2.sql"}]
    # the common prefix runs into "SELECT " but is cut back to the line boundary
    assert load_pair_inputs(tmp_path, pairs, 2) == [("SELECT 1;", "SELECT 10;"), ("SELECT c0 FROM t0;", "SELECT 2;")]


def test_load_pair_inputs_gives_none_when_an_input_is_missing(tmp_path):
    pairs = [{"id": 0, "a": {"args": [], "stdin": "inputs:missing"}, "b": [1]}]
    with pytest.warns(UserWarning):
        assert load_pair_inputs(tmp_path, pairs, 1) is None
