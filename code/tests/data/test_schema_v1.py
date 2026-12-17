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


def _edit_npz(pkg, fn):
    import numpy as np
    with np.load(pkg / "elements.npz") as z:
        arrays = {k: z[k] for k in z.files}
    fn(arrays)
    np.savez(pkg / "elements.npz", **arrays)
    write_manifest(pkg)


def test_non_object_records_are_reported_not_raised(pkg):
    _edit(pkg, "mutants_all.json", lambda m: m.append(None))
    assert any("mutants_all.json: 1 entries are not objects" in e for e in check_schema_v1(pkg))


def test_non_object_pairs_are_reported_not_raised(pkg):
    _edit(pkg, "pairs.json", lambda p: p.append(None))
    assert any("pairs.json: 1 entries are not objects" in e for e in check_schema_v1(pkg))


def test_non_integer_outcome_ids(pkg):
    _edit(pkg, "mutants_all.json", lambda m: m[0].update({"kills": [None]}))
    assert any("'kills' must be a list of pair ids" in e for e in check_schema_v1(pkg, check_expected=False))


def test_non_object_element_metadata(pkg):
    (pkg / "elements_meta.json").write_text("null")
    write_manifest(pkg)
    assert any("elements_meta.json: must be an object" in e for e in check_schema_v1(pkg))


def test_branch_and_function_arrays_are_required(pkg):
    _edit_npz(pkg, lambda a: (a.pop("0_a_branch"), a.pop("1_b_func")))
    errors = check_schema_v1(pkg, check_expected=False)
    assert any("2 coverage arrays of valid pairs are absent" in e and "0_a_branch" in e for e in errors)


def test_empty_coverage_array_is_allowed(pkg):
    import numpy as np
    _edit_npz(pkg, lambda a: a.update({"2_b_func": np.array([], dtype=np.int64)}))
    assert not any("absent" in e for e in check_schema_v1(pkg, check_expected=False))


def test_coverage_indices_must_be_integers(pkg):
    import numpy as np
    _edit_npz(pkg, lambda a: a.update({"0_b_line": np.array([2.0, 3.0, 4.5])}))
    assert any("not integer indices" in e and "0_b_line" in e for e in check_schema_v1(pkg, check_expected=False))


def test_every_reference_row_is_required_once(pkg):
    _edit(pkg, "expected_metrics.json", lambda e: e["rows"].pop())
    assert any("rows must cover each (MR, suite)" in e and "missing" in e for e in check_schema_v1(pkg))
    _edit(pkg, "expected_metrics.json", lambda e: e.update({"rows": []}))
    assert any("rows must cover each (MR, suite)" in e for e in check_schema_v1(pkg))


def test_duplicate_reference_row(pkg):
    _edit(pkg, "expected_metrics.json", lambda e: e["rows"].append(dict(e["rows"][0])))
    assert any("duplicate" in e for e in check_schema_v1(pkg))


def test_reference_row_needs_every_numeric_field(pkg):
    _edit(pkg, "expected_metrics.json", lambda e: e["rows"][0].pop("ms"))
    assert any("rows lack mr, suite or a numeric" in e for e in check_schema_v1(pkg))


def test_field_types(pkg):
    _edit(pkg, "pairs.json", lambda p: p[0]["a"].update({"argv": [123], "stdin": 5}))
    _edit(pkg, "subject_meta.json", lambda m: m.update({"package_version": 1}))
    errors = check_schema_v1(pkg, check_expected=False)
    assert any("Input encoding" in e and "ids 0" in e for e in errors)
    assert any("package_version must be a string" in e for e in errors)


def test_population_must_agree_with_counts_and_records(pkg):
    _edit(pkg, "population.json", lambda p: p["run_set"].update({"size": 999}))
    assert any("run_set.size 999" in e for e in check_schema_v1(pkg))
    _edit(pkg, "population.json", lambda p: p.update({"run_set": "all"}))
    assert any("population.json: must hold" in e for e in check_schema_v1(pkg))


def test_population_mids_must_match(pkg):
    _edit(pkg, "population.json", lambda p: p["run_set"].update({"mids": [0, 1, 7]}))
    assert any("run_set.mids differ" in e for e in check_schema_v1(pkg))


def test_unsupported_declared_schema_version(pkg):
    _edit(pkg, "subject_meta.json", lambda m: m.update({"schema_version": "mteval-package/2"}))
    (pkg / "expected_metrics.json").unlink()
    write_manifest(pkg)
    ok, errors = validate_subject_dataset(pkg)
    assert not ok and any("unsupported schema_version 'mteval-package/2'" in e for e in errors)


def test_pairs_outside_the_ten_suites_need_no_reference_row(pkg):
    # suite 0 holds pairs outside the 10 original suites; the packer writes rows for suites 1..10 only
    _edit(pkg, "pairs.json", lambda p: p[2].update({"suite": 0}))
    assert any("extra" in e and "('m2', 1)" in e for e in check_schema_v1(pkg))
    _edit(pkg, "expected_metrics.json", lambda e: e["rows"].pop())
    assert check_schema_v1(pkg) == []


def test_factory_status_name_is_accepted(pkg):
    _edit(pkg, "clean.json", lambda c: c.update({"2": {"status": "nondet_or_status"}}))
    assert not any("unknown status" in e for e in check_schema_v1(pkg, check_expected=False))


def test_older_layout_is_not_held_to_schema_v1(tmp_path):
    from dataset_fixtures import make_package
    assert validate_subject_dataset(make_package(tmp_path / "old"), verify_hashes=True) == (True, [])


def test_cell_status_from_lists_orders_timeout_crash_violated():
    from mteval.dataset.schema_v1 import cell_status_from_lists
    rec = {"kills": [0, 1, 3], "crashes": [1, 2], "timedout": [2, 3]}
    assert cell_status_from_lists(rec) == {"0": "violated", "1": "crash", "2": "timeout", "3": "timeout"}


def test_cell_status_agreeing_with_the_lists_passes_and_a_mismatch_is_reported(pkg):
    def add(recs, status):
        recs[0]["cell_status"], recs[1]["cell_status"] = {"0": "violated", "1": "violated"}, {"2": status}
    _edit(pkg, "mutants_all.json", lambda r: add(r, "output_cap"))  # mutant 1: pair 2 in kills and crashes
    assert check_schema_v1(pkg) == []
    _edit(pkg, "mutants_all.json", lambda r: add(r, "violated"))
    assert any("cell_status violated cells disagree" in e for e in check_schema_v1(pkg))
    _edit(pkg, "mutants_all.json", lambda r: add(r, "oom"))
    assert any("unknown values ['oom']" in e for e in check_schema_v1(pkg))
