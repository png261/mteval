"""Strict checks of schema mteval-package/1 (mteval.dataset.schema_v1), on a hand-built package."""
import json

import pytest

from dataset_fixtures import make_v1_schema_package, write_manifest
from mteval.dataset.schema_v1 import check_schema_v1
from mteval.dataset.template import validate_subject_dataset


def _edit(pkg, name, fn):
    path = pkg / name
    data = json.loads(path.read_text())
    fn(data)
    path.write_text(json.dumps(data))
    write_manifest(pkg)


@pytest.fixture
def pkg(tmp_path):
    return make_v1_schema_package(tmp_path / "toy")


def test_conforming_package_has_no_errors(pkg):
    assert check_schema_v1(pkg) == []
    assert validate_subject_dataset(pkg, verify_hashes=True) == (True, [])


def test_missing_required_file(pkg):
    (pkg / "population.json").unlink()
    write_manifest(pkg)
    assert any("population.json" in e for e in check_schema_v1(pkg))


def test_unknown_tier_and_missing_meta_field(pkg):
    def f(m):
        m["tier"] = "huge"
        del m["package_version"]
    _edit(pkg, "subject_meta.json", f)
    errors = check_schema_v1(pkg)
    assert any("tier 'huge'" in e for e in errors)
    assert any("package_version" in e for e in errors)


def test_pair_ids_and_input_encoding(pkg):
    def f(pairs):
        pairs[1]["a"] = {"args": ["x"]}
        pairs[2]["id"] = 7
    _edit(pkg, "pairs.json", f)
    errors = check_schema_v1(pkg, check_expected=False)
    assert any("ids must be 0..n-1" in e for e in errors)
    assert any("Input encoding" in e and "ids 1" in e for e in errors)


def test_mr_spec_must_match_pairs(pkg):
    _edit(pkg, "mr_spec.json", lambda spec: spec.pop())
    assert any("mr_spec.json: MR ids" in e for e in check_schema_v1(pkg))


def test_clean_status_and_kills_on_invalid_pairs(pkg):
    _edit(pkg, "clean.json", lambda c: c.update({"2": {"status": "fail"}}))
    errors = check_schema_v1(pkg, check_expected=False)
    # pair 2 is now invalid, but mutant 1 kills and crashes on it, and seeded fault v1 kills on it
    assert any("mutant 1: kills on 1 pairs that are not valid (ids 2)" in e for e in errors)
    assert any("mutant 1: crashes on 1 pairs" in e for e in errors)
    assert any("faults/v1.json: kills" in e for e in errors)
    assert any("counts.valid_pairs = 3 but the data has 2" in e for e in errors)


def test_unknown_clean_status(pkg):
    _edit(pkg, "clean.json", lambda c: c.update({"0": {"status": "ok"}}))
    assert any("unknown status" in e for e in check_schema_v1(pkg, check_expected=False))


def test_control_build_must_kill_nothing(pkg):
    _edit(pkg, "faults/orig.json", lambda f: f.update({"kills": [0]}))
    assert any("faults/orig.json" in e and "kill nothing" in e for e in check_schema_v1(pkg))


def test_counts_must_match_the_data(pkg):
    _edit(pkg, "subject_meta.json", lambda m: m["counts"].update({"mutants_run": 5}))
    errors = check_schema_v1(pkg)
    assert any("counts.mutants_run = 5 but the data has 3" in e for e in errors)
    assert any("exceeds counts.mutants_population" in e for e in errors)


def test_expected_metrics_are_recomputed(pkg):
    _edit(pkg, "expected_metrics.json", lambda e: e["rows"][0].update({"mc_line": 0.3}))
    errors = check_schema_v1(pkg)
    assert any("expected_metrics.json" in e and "mc_line" in e for e in errors)
    assert check_schema_v1(pkg, check_expected=False) == []


def test_coverage_index_outside_universe(pkg):
    _edit(pkg, "elements_meta.json", lambda m: m.update({"n_line": 3}))
    assert any("outside the element universe" in e for e in check_schema_v1(pkg, check_expected=False))


def test_older_layout_is_not_held_to_schema_v1(tmp_path):
    from dataset_fixtures import make_package
    assert validate_subject_dataset(make_package(tmp_path / "old"), verify_hashes=True) == (True, [])
