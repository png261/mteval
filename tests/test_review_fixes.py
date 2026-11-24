"""Regression tests for the code-review fixes (gatekeeper, stats, telemetry, downloads, ...)."""
import hashlib
import io
import json
import math
import tarfile
import time
import warnings

import httpx
import numpy as np
import pytest

import mteval.metrics._common as arms
from mteval.metrics import get_metric


@pytest.fixture(autouse=True)
def _fresh_warnings():
    arms._warned.clear()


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


# ----------------------------------------------------------------------- stats
def test_fisher_inverse_does_not_overflow():
    from mteval.inference.correlations import inv_fisher_z, fisher_z_transform
    assert inv_fisher_z(400.0) == pytest.approx(1.0)
    assert inv_fisher_z(fisher_z_transform(0.5)) == pytest.approx(0.5)


def test_dersimonian_laird_pvalue_and_keys():
    from mteval.inference.random_effects import dersimonian_laird_meta_analysis as dl
    res = dl([0.9, 0.1, 0.8, 0.0, 0.95], [60] * 5)
    assert 0 < res["p_value"] < 1e-15            # was exactly 0.0 with 1 - cdf
    assert dl([0.3], [50])["num_subjects"] == 1 and dl([], [])["num_subjects"] == 0
    with pytest.raises(ValueError):
        dl([0.1, 0.2], [10])


def test_holm_and_bootstrap_wrappers():
    from mteval.inference.bootstrap import paired_bootstrap_ci
    from mteval.inference.holm import holm_bonferroni_correction
    rej = holm_bonferroni_correction([0.0001, float("nan"), 0.04, 0.5])
    assert rej == [True, False, False, False] and all(type(v) is bool for v in rej)
    x = np.arange(30.0)
    obs, lo, hi = paired_bootstrap_ci(x + 1.0 + np.sin(x), x)
    assert lo < obs < hi
    assert paired_bootstrap_ci(x + 1.0, x) == (1.0, 1.0, 1.0)


def test_latex_export_escapes_metric_names(tmp_path):
    from mteval.inference.reporter import export_latex_table, tex_escape
    assert tex_escape("C_stmt & 100%") == r"C\_stmt \& 100\%"
    out = tmp_path / "t.tex"
    export_latex_table({"C_stmt": {"ci_95": [0, 1], "p_value": 0.01, "pooled_rho": .1, "q_stat": 1, "i_squared": 0}}, out)
    text = out.read_text()
    assert r"\texttt{C\_stmt}" in text and "booktabs" in text


# --------------------------------------------------------------------- catalog
def test_catalog_empty_dict_is_respected_and_packaged_wins(tmp_path, monkeypatch):
    from mteval.data_loader.catalog import Catalog
    assert Catalog({}).subjects == {}
    stale = {"version": "0", "subjects": {"sqlite": {"md5": "stale", "tier": "x"}, "mine": {"tier": "custom"}}}
    monkeypatch.setenv("MTEVAL_DATA_DIR", str(tmp_path))
    (tmp_path / "catalog.json").write_text(json.dumps(stale))
    cat = Catalog.load()
    assert cat.get_subject("sqlite")["md5"] != "stale"      # packaged data is authoritative
    assert cat.get_subject("mine") == {"tier": "custom"}    # user additions survive
    assert Catalog({"subjects": {"a": {"tier": None}}}).filter_subjects(tier="large") == []


# ---------------------------------------------------------------------- reader
def _write_dataset(path, n_line=10, extra_meta=None):
    path.mkdir(parents=True, exist_ok=True)
    arrays = {
        "0_a_line": np.array([1, 2, 3], np.int32), "0_a_hits": np.array([5, 1, 2], np.int8),
        "0_b_line": np.array([2, 3, 4], np.int32), "0_b_hits": np.array([1, 1, 9], np.int8),
        "0_a_branch": np.array([0, 1], np.int32), "0_b_branch": np.array([1, 2], np.int32),
        "0_a_func": np.array([0], np.int32), "0_b_func": np.array([0, 1], np.int32),
    }
    for p in (1, 2):
        for s in "ab":
            arrays[f"{p}_{s}_line"] = np.array([p], np.int32)
            arrays[f"{p}_{s}_hits"] = np.array([1], np.int8)
            arrays[f"{p}_{s}_branch"] = np.array([p], np.int32)
            arrays[f"{p}_{s}_func"] = np.array([p], np.int32)
    np.savez(path / "elements.npz", **arrays)
    meta = {"n_pairs": 3, "n_line": n_line, "n_branch": 6, "n_func": 4}
    meta.update(extra_meta or {})
    (path / "elements_meta.json").write_text(json.dumps(meta))
    return path


def test_reader_exposes_lines_hits_branches_functions(tmp_path):
    from mteval.telemetry.reader import load_telemetry
    tel = load_telemetry(_write_dataset(tmp_path / "s"))
    assert {"elements", "lines", "branches", "functions"} <= set(tel)
    assert tel["lines"].shape == (3, 2, 10) and tel["branches"].shape == (3, 2, 6)
    row = tel["lines"][0]
    assert row[0, 1] == 5 and row[1, 4] == 9 and row[0, 0] == 0   # hit counts, not 0/1
    assert tel["elements"][0][0, 1] == 1                           # legacy key stays binary
    assert tel["branches"][np.array([0])].tolist()[0][0][:3] == [1, 1, 0]
    suite = np.array([0])
    assert get_metric("C_branch").compute(suite, tel) == pytest.approx(3 / 6)   # true branch coverage
    assert get_metric("BCMD").compute(suite, tel) == 2.0                         # arms differ on 0 and 2
    assert get_metric("SFMD").compute(suite, tel) == 5 + 0 + 1 + 9               # uses the counts
    assert get_metric("C_func").compute(suite, tel) == pytest.approx(2 / 4)
    with pytest.raises(IndexError):
        tel["lines"][3]


def test_reader_out_of_range_ids_warn_and_missing_meta_is_inferred(tmp_path):
    from mteval.telemetry.reader import load_telemetry
    tel = load_telemetry(_write_dataset(tmp_path / "s", n_line=3))
    with pytest.warns(RuntimeWarning, match="outside"):
        tel["lines"][0]
    d = _write_dataset(tmp_path / "t")
    (d / "elements_meta.json").write_text(json.dumps({"n_pairs": 3}))
    with pytest.warns(RuntimeWarning, match="inferred"):
        tel = load_telemetry(d)
    assert tel["lines"].shape[2] == 5        # max line id 4 + 1, not a silent 1000


def test_reader_picks_distance_and_spectra_by_name(tmp_path):
    from mteval.telemetry.reader import load_telemetry
    np.savez(tmp_path / "distances.npz", input_dist=np.ones((2, 2)), coverage_jaccard=np.zeros((2, 2)))
    np.savez(tmp_path / "sbfl_spectra.npz", realbug_spectra=np.ones((3, 4)))
    tel = load_telemetry(tmp_path)
    assert tel["distances"].sum() == 0 and tel["spectra"].shape == (3, 4)


def test_writer_and_reader_use_the_same_schema(tmp_path):
    from mteval.telemetry.writer import save_all_telemetry
    from mteval.telemetry.reader import load_telemetry
    save_all_telemetry(tmp_path, np.ones((2, 2, 3)), distances=np.eye(2), spectra=np.ones((3, 4)))
    tel = load_telemetry(tmp_path)
    assert tel["distances"].shape == (2, 2) and tel["spectra"].shape == (3, 4)
    with np.load(tmp_path / "distances.npz") as d:
        assert "coverage_jaccard" in d


# ---------------------------------------------------------- metric robustness
def test_d_dist_fallback_matches_old_formula_without_n2e_memory():
    rng = np.random.default_rng(0)
    el = (rng.random((12, 2, 40)) < 0.3).astype(np.uint8)
    suite = np.array([1, 4, 5, 9, 11])
    sel = el[suite].reshape(len(suite), -1).astype(float)
    dm = np.linalg.norm(sel[:, None, :] - sel[None, :, :], axis=-1)
    old = np.mean(dm[~np.eye(len(suite), dtype=bool)]) / (np.max(dm) + 1e-9)
    assert get_metric("D_dist").compute(suite, {"elements": el}) == pytest.approx(old)


def test_two_dimensional_fallbacks_are_consistent_and_empty_suites_work():
    el = np.array([[1, 1, 0, 1, 0, 0]], np.uint8)       # (1, 2E): src = [1,1,0], fol = [1,0,0]
    t = {"elements": el}
    s = np.array([0])
    assert get_metric("C_diff").compute(s, t) == pytest.approx(1 / 3)
    assert get_metric("C_pair").compute(s, t) == pytest.approx(1 / 3)       # was plain coverage 0.5
    assert get_metric("C_diff_entropy").compute(s, t) <= 1.0
    empty = np.array([], int)
    for name in ("C_diff", "C_pair", "C_gain", "C_common", "C_hit_diff", "D_info", "D_exec", "C_diff_entropy", "C_sub"):
        assert get_metric(name).compute(empty, t) == 0.0


# --------------------------------------------------------------- sandbox/runner
def test_sandbox_timeout_kills_process_group_and_reports_124():
    from mteval.core.sandbox import ExecutionSandbox, TIMEOUT_RETURNCODE, NOT_FOUND_RETURNCODE
    sb = ExecutionSandbox(timeout_sec=1)
    t0 = time.time()
    code, _, err = sb.run_command(["sh", "-c", "sleep 30 & wait"])
    assert code == TIMEOUT_RETURNCODE == 124 and time.time() - t0 < 10 and "timed out" in err
    assert sb.run_command(["definitely-not-a-program"])[0] == NOT_FOUND_RETURNCODE
    assert sb.run_command(["sh", "-c", "echo hi; exit 3"])[:2] == (3, "hi\n")
    assert sb.run_command(["sh", "-c", "kill -SEGV $$"])[0] == -11


def test_runner_checks_the_relation_when_given_an_oracle(tmp_path):
    from mteval.core.runner import PairRunner
    prog = tmp_path / "echo.sh"
    prog.write_text("#!/bin/sh\necho $1\n")
    prog.chmod(0o755)
    r = PairRunner()
    ok, info = r.run_pair(prog, "a", "b")
    assert ok and info["relation_checked"] is False
    ok, info = r.run_pair(prog, "a", "b", oracle=lambda s, f: s == f)
    assert not ok and info["relation_holds"] is False
    assert r.run_pair(prog, "a", "a", oracle=lambda s, f: s == f)[0]


# -------------------------------------------------------- integrity / cache ids
def test_manifest_rejects_paths_outside_the_subject(tmp_path):
    from mteval.data_loader.integrity import verify_manifest
    subj = tmp_path / "s"
    subj.mkdir()
    (subj / "a.txt").write_text("x")
    (tmp_path / "secret.txt").write_text("secret")
    h = hashlib.sha256(b"x").hexdigest().upper()
    (subj / "MANIFEST.sha256").write_text(f"{h} *a.txt\n{'0' * 64}  ../secret.txt\n")
    ok, errors = verify_manifest(subj)
    assert not ok and list(errors) == ["../secret.txt"] and "escapes" in errors["../secret.txt"]


def test_subject_ids_are_validated_and_lookups_do_not_create_dirs(tmp_path, monkeypatch):
    from mteval.data_loader import cache
    from mteval.core.subject import Subject
    from mteval.exceptions import SubjectNotFoundError
    monkeypatch.delenv("MTEVAL_DATA_DIR", raising=False)
    monkeypatch.setattr(cache.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(cache, "_workspace_dir", lambda: None)
    for bad in ("../x", "/etc", "a/b", ".hidden", ""):
        with pytest.raises(ValueError):
            cache.validate_subject_id(bad)
    assert cache.get_subject_dir("sqlite") == tmp_path / ".cache" / "mteval" / "subjects" / "sqlite"
    assert not cache.is_subject_cached("sqlite") and cache.list_cached_subjects() == []
    assert not (tmp_path / ".cache").exists()                      # read-only lookups create nothing
    with pytest.raises(SubjectNotFoundError):
        Subject("../escape")


def test_subject_reads_pairs_jsonl_so_mr_ids_exist(tmp_path):
    from mteval.core.subject import Subject
    (tmp_path / "config.json").write_text("{}")
    d = _write_dataset(tmp_path / "telemetry")
    (tmp_path / "pairs.jsonl").write_text("\n".join(json.dumps({"id": i, "mr": f"mr{i % 2}"}) for i in range(3)))
    tel = Subject(str(tmp_path)).telemetry
    assert tel["mr_ids"].tolist() == ["mr0", "mr1", "mr0"]
    assert get_metric("A_kMR1_branch").compute(np.array([0, 1, 2]), tel) > 0


def test_corrupt_subject_json_warns(tmp_path):
    from mteval.core.subject import Subject
    (tmp_path / "config.json").write_text("{}")
    (tmp_path / "mutants.json").write_text("{not json")
    with pytest.warns(RuntimeWarning, match="mutants.json"):
        Subject(str(tmp_path))


# ---------------------------------------------------------------------- zenodo
def _tarball(members):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for name, payload in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(payload)
            tar.addfile(info, io.BytesIO(payload))
    return buf.getvalue()


def _client(tmp_path, monkeypatch, tarball, *, record_md5=None, catalog_md5=None, filename="sqlite.tar.gz"):
    from mteval.data_loader import cache, zenodo
    from mteval.data_loader.catalog import Catalog
    monkeypatch.setenv("MTEVAL_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setattr(cache, "_workspace_dir", lambda: None)
    meta = {"tarball": "sqlite.tar.gz"}
    if catalog_md5:
        meta["md5"] = catalog_md5
    monkeypatch.setattr(zenodo.Catalog, "load", classmethod(lambda cls, path=None: Catalog({"subjects": {"sqlite": meta}})))
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        if request.url.path.startswith("/api/deposit/"):
            return httpx.Response(403, json={"message": "forbidden"})
        if request.url.path == "/api/records/1":
            entry = {"key": filename, "links": {"self": "https://zenodo.org/api/records/1/files/x/content"}}
            if record_md5:
                entry["checksum"] = f"md5:{record_md5}"
            return httpx.Response(200, json={"files": [entry]})
        return httpx.Response(200, content=tarball)

    return zenodo.ZenodoClient(transport=httpx.MockTransport(handler)), calls


GOOD = {"sqlite/config.json": b"{}", "sqlite/data.txt": b"payload"}


def test_download_succeeds_with_fallback_to_public_record_and_checks_md5(tmp_path, monkeypatch):
    tb = _tarball(GOOD)
    client, calls = _client(tmp_path, monkeypatch, tb, record_md5=hashlib.md5(tb).hexdigest(),
                            catalog_md5=hashlib.md5(tb).hexdigest())
    out = client.download_subject("sqlite", record_id="1")
    assert (out / "data.txt").read_bytes() == b"payload"
    assert any("/deposit/" in c for c in calls) and any("/records/1" in c for c in calls)
    assert not list((tmp_path / "data").glob("mteval_dl_*"))           # temp dir cleaned


@pytest.mark.parametrize("record_md5,catalog_md5", [("0" * 32, None), (None, "0" * 32)])
def test_download_rejects_checksum_mismatch(tmp_path, monkeypatch, record_md5, catalog_md5):
    from mteval.exceptions import ZenodoDownloadError
    client, _ = _client(tmp_path, monkeypatch, _tarball(GOOD), record_md5=record_md5, catalog_md5=catalog_md5)
    with pytest.raises(ZenodoDownloadError, match="Checksum mismatch"):
        client.download_subject("sqlite", record_id="1")
    assert not (tmp_path / "data" / "subjects" / "sqlite").exists()
    assert not list((tmp_path / "data").glob("mteval_dl_*"))


def test_download_rejects_path_traversal_archive(tmp_path, monkeypatch):
    from mteval.exceptions import ZenodoDownloadError
    client, _ = _client(tmp_path, monkeypatch, _tarball({**GOOD, "../evil.txt": b"x"}))
    with pytest.raises(ZenodoDownloadError):
        client.download_subject("sqlite", record_id="1")
    assert not (tmp_path / "evil.txt").exists() and not (tmp_path / "data" / "evil.txt").exists()


def test_download_rejects_wrong_bundle_and_bad_manifest(tmp_path, monkeypatch):
    from mteval.exceptions import ZenodoDownloadError
    # the record has no 'sqlite.tar.gz', only another subject's package: must not "succeed"
    client, _ = _client(tmp_path, monkeypatch, _tarball({"duckdb/config.json": b"{}"}), filename="duckdb.tar.gz")
    with pytest.raises(ZenodoDownloadError, match="does not contain"):
        client.download_subject("sqlite", record_id="1")
    bad = {**GOOD, "sqlite/MANIFEST.sha256": ("0" * 64 + "  data.txt\n").encode()}
    client, _ = _client(tmp_path, monkeypatch, _tarball(bad))
    with pytest.raises(ZenodoDownloadError, match="Integrity check failed"):
        client.download_subject("sqlite", record_id="1")
    assert not (tmp_path / "data" / "subjects" / "sqlite").exists()


def test_download_refuses_invalid_ids_and_non_subject_targets(tmp_path, monkeypatch):
    from mteval.exceptions import ZenodoDownloadError
    client, _ = _client(tmp_path, monkeypatch, _tarball(GOOD))
    with pytest.raises(ValueError):
        client.download_subject("../../x", record_id="1")
    precious = tmp_path / "precious"
    precious.mkdir()
    (precious / "keep.txt").write_text("do not delete")
    with pytest.raises(ZenodoDownloadError, match="non-subject"):
        client.download_subject("sqlite", record_id="1", target_dir=precious, force=True)
    assert (precious / "keep.txt").exists()


def test_uploader_streams_the_file_with_content_length(tmp_path):
    from mteval.data_loader.zenodo_uploader import ZenodoUploader
    payload = b"x" * 3_000_000
    f = tmp_path / "my pkg.tar.gz"
    f.write_bytes(payload)
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"], seen["len"] = str(request.url), request.headers.get("content-length")
        seen["body"] = b"".join(request.stream)
        return httpx.Response(201, json={"key": "my pkg.tar.gz", "size": len(payload), "checksum": "md5:1"})

    up = ZenodoUploader(token="t", transport=httpx.MockTransport(handler))
    res = up.upload_file("https://zenodo.org/api/files/bucket", f)
    assert seen["len"] == str(len(payload)) and seen["body"] == payload
    assert seen["url"].endswith("my%20pkg.tar.gz") and res["size"] == len(payload)
    with pytest.raises(FileNotFoundError):
        up.upload_file("https://zenodo.org/api/files/bucket", tmp_path / "missing")


# ------------------------------------------------------------- template / audit
def test_template_can_verify_manifest_hashes(tmp_path):
    from mteval.data_loader.template import validate_subject_dataset
    ok, errors = validate_subject_dataset(tmp_path, verify_hashes=True)
    assert not ok and any("Missing required" in e for e in errors)
