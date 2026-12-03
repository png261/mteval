import json

import pytest
from typer.testing import CliRunner

from dataset_fixtures import default_mutants as _mutants, make_package, write_manifest
from mteval.dataset.quality import ERROR, WARN, audit_dataset


def ids(rep, level=None):
    return {f.check_id for f in rep.findings if level is None or f.level == level}


def test_valid_package_has_no_errors_and_reports_measured_properties(tmp_path):
    rep = audit_dataset(make_package(tmp_path / "toy"))
    assert rep.passed, rep.errors
    assert rep.metrics["n_pairs"] == 3 and rep.metrics["n_mutants"] == 3
    assert rep.metrics["kill_crash_overlap_cells"] == 1
    assert rep.metrics["reached_rate"] == pytest.approx(2 / 3, abs=1e-3)
    json.dumps(rep.to_dict())  # the report is serialisable


def test_missing_required_files_are_errors(tmp_path):
    pkg = make_package(tmp_path / "toy")
    (pkg / "clean.json").unlink()
    rep = audit_dataset(pkg, live_exec_test=False)
    assert not rep.passed and "S1" in ids(rep, ERROR)


def test_tampered_file_fails_the_manifest(tmp_path):
    pkg = make_package(tmp_path / "toy")
    (pkg / "pairs.json").write_text((pkg / "pairs.json").read_text() + " ")
    rep = audit_dataset(pkg, live_exec_test=False)
    assert "I1" in ids(rep, ERROR)
    assert "I1" not in ids(audit_dataset(pkg, live_exec_test=False, verify_hashes=False))


def test_kill_index_out_of_range_is_an_error(tmp_path):
    muts = _mutants()
    muts[0]["kills"] = [0, 99]
    rep = audit_dataset(make_package(tmp_path / "toy", mutants=muts), live_exec_test=False)
    assert "G3" in ids(rep, ERROR)


def test_kill_on_an_unreached_mutant_is_an_error(tmp_path):
    muts = _mutants()
    muts[2]["kills"] = [0]          # mutant 2 is marked unreached
    rep = audit_dataset(make_package(tmp_path / "toy", mutants=muts), live_exec_test=False)
    assert "G8" in ids(rep, ERROR)


def test_kill_on_an_invalid_pair_is_an_error_when_restricted(tmp_path):
    clean = {"0": {"status": "fail"}, "1": {"status": "pass"}, "2": {"status": "pass"}}
    rep = audit_dataset(make_package(tmp_path / "toy", clean=clean), live_exec_test=False)
    assert "G10" in ids(rep, ERROR)


def test_crash_contaminated_kills_and_thin_ground_truth_are_warnings(tmp_path):
    rep = audit_dataset(make_package(tmp_path / "toy"), live_exec_test=False)
    assert {"G5", "G6"} <= ids(rep, WARN)
    assert rep.metrics["killed_only_via_crash_cells"] == 1
    assert rep.metrics["n_killed_mutants_strict"] == 1


def test_timedout_cells_count_as_crashes(tmp_path):
    muts = _mutants()
    muts[1] = {"id": 1, "mid": 1, "status": "ok", "kills": [2], "timedout": [2], "reached": 1}
    rep = audit_dataset(make_package(tmp_path / "toy", mutants=muts), live_exec_test=False)
    assert rep.metrics["kill_crash_overlap_cells"] == 1


def test_non_contiguous_pair_ids_and_trivial_pairs(tmp_path):
    pairs = [{"id": 0, "mr": "m", "a": [1], "b": [1]}, {"id": 1, "mr": "m", "a": [2], "b": [2]},
             {"id": 5, "mr": "m", "a": [3], "b": [4]}]
    rep = audit_dataset(make_package(tmp_path / "toy", pairs=pairs), live_exec_test=False)
    assert "P1" in ids(rep, ERROR)
    assert "P7" in ids(rep, WARN)


def test_missing_input_files_are_errors(tmp_path):
    pairs = [{"id": i, "mr": "m", "a": f"inputs/{i}_a.sql", "b": f"inputs/{i}_b.sql"} for i in range(3)]
    rep = audit_dataset(make_package(tmp_path / "toy", pairs=pairs), live_exec_test=False)
    assert "P5" in ids(rep, ERROR)


def test_missing_provenance_is_a_warning(tmp_path):
    pkg = make_package(tmp_path / "toy")
    meta = json.loads((pkg / "subject_meta.json").read_text())
    meta.pop("toolchain")
    (pkg / "subject_meta.json").write_text(json.dumps(meta))
    write_manifest(pkg)
    assert "V1" in ids(audit_dataset(pkg, live_exec_test=False), WARN)


def test_cli_exits_nonzero_only_on_errors(tmp_path):
    from mteval.cli import app
    good = make_package(tmp_path / "good")
    bad = make_package(tmp_path / "bad")
    (bad / "clean.json").unlink()
    r = CliRunner()
    assert r.invoke(app, ["dataset", "audit", str(good), "--skip-exec"]).exit_code == 0
    assert r.invoke(app, ["dataset", "audit", str(bad), "--skip-exec"]).exit_code == 1
