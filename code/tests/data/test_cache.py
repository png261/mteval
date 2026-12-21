"""
Unit tests for subject directory resolution across the repo workspace and the cache.
"""

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mteval.data_loader import cache
import pytest


def _make_subject(path: Path, complete: bool = True) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    if complete:
        (path / "config.json").write_text("{}")
    return path


class TestSubjectResolution(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.home = root / "home"
        self.data_dir = root / "data"
        self.workspace = root / "repo" / "mteval_dataset"
        self.home.mkdir()

        env = {k: v for k, v in os.environ.items() if k != "MTEVAL_DATA_DIR"}
        for p in (
            mock.patch.dict(os.environ, env, clear=True),
            mock.patch.object(cache.Path, "home", return_value=self.home),
            mock.patch.object(cache, "_workspace_dir", return_value=self.workspace),
        ):
            p.start()
            self.addCleanup(p.stop)
        self.default_cache = self.home / ".cache" / "mteval"

    def test_incomplete_workspace_does_not_hide_cache(self):
        _make_subject(self.workspace / "subjects" / "duckdb", complete=False)
        cached = _make_subject(self.default_cache / "subjects" / "duckdb")
        self.assertEqual(cache.get_subject_dir("duckdb"), cached)
        self.assertTrue(cache.is_subject_cached("duckdb"))

    def test_workspace_preferred_without_env(self):
        ws = _make_subject(self.workspace / "subjects" / "sqlite")
        _make_subject(self.default_cache / "subjects" / "sqlite")
        self.assertEqual(cache.get_subject_dir("sqlite"), ws)

    def test_env_data_dir_beats_workspace(self):
        _make_subject(self.workspace / "subjects" / "sqlite")
        certified = _make_subject(self.data_dir / "subjects" / "sqlite")
        with mock.patch.dict(os.environ, {"MTEVAL_DATA_DIR": str(self.data_dir)}):
            self.assertEqual(cache.get_subject_dir("sqlite"), certified)

    def test_env_data_dir_falls_back_to_workspace(self):
        ws = _make_subject(self.workspace / "subjects" / "sqlite")
        with mock.patch.dict(os.environ, {"MTEVAL_DATA_DIR": str(self.data_dir)}):
            self.assertEqual(cache.get_subject_dir("sqlite"), ws)

    def test_download_dir_is_always_in_cache(self):
        _make_subject(self.workspace / "sqlite")
        _make_subject(self.workspace / "subjects" / "sqlite")
        self.assertEqual(cache.get_download_dir("SQLite"), self.default_cache / "subjects" / "sqlite")

    def test_missing_subject_resolves_to_download_dir(self):
        self.assertEqual(cache.get_subject_dir("nope"), cache.get_download_dir("nope"))
        self.assertFalse(cache.is_subject_cached("nope"))

    def test_list_matches_is_subject_cached(self):
        _make_subject(self.workspace / "subjects" / "sqlite")
        _make_subject(self.workspace / "case_1")
        _make_subject(self.default_cache / "datasets" / "z3")
        _make_subject(self.default_cache / "subjects" / "broken", complete=False)
        listed = cache.list_cached_subjects()
        self.assertEqual(listed, ["case_1", "sqlite", "z3"])
        for sid in listed:
            self.assertTrue(cache.is_subject_cached(sid))

    def test_no_workspace_outside_source_checkout(self):
        with mock.patch.object(cache, "_workspace_dir", return_value=None):
            cached = _make_subject(self.default_cache / "subjects" / "sqlite")
            self.assertEqual(cache.get_subject_dir("sqlite"), cached)
            self.assertEqual(cache.list_cached_subjects(), ["sqlite"])


class TestDownloadTarget(unittest.TestCase):
    def test_forced_download_never_touches_workspace(self):
        import io
        import tarfile
        from mteval.data_loader.zenodo import ZenodoClient

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            workspace = root / "repo" / "mteval_dataset"
            built = _make_subject(workspace / "subjects" / "sqlite")
            (built / "config.json").write_text('{"origin": "factory"}')
            other = _make_subject(workspace / "subjects" / "duckdb")
            data_dir = root / "data"

            # Package using the nested subjects/<sid>/ layout that triggers the cleanup rmtree.
            tar_src = root / "sqlite.tar.gz"
            with tarfile.open(tar_src, "w:gz") as tar:
                payload = b'{"origin": "zenodo"}'
                info = tarfile.TarInfo("subjects/sqlite/config.json")
                info.size = len(payload)
                tar.addfile(info, io.BytesIO(payload))

            client = ZenodoClient.__new__(ZenodoClient)
            client.base_url = "https://example.invalid"
            client.headers = {}
            client.get_record_files = lambda record_id: [{"filename": "sqlite.tar.gz", "links": {"download": "x"}}]
            client.download_file_stream = lambda url, dest: Path(dest).write_bytes(tar_src.read_bytes())

            from mteval.data_loader.catalog import Catalog
            no_checksum = Catalog({"subjects": {"sqlite": {"tarball": "sqlite.tar.gz"}}})
            with mock.patch.dict(os.environ, {"MTEVAL_DATA_DIR": str(data_dir)}), \
                 mock.patch.object(cache, "_workspace_dir", return_value=workspace), \
                 mock.patch("mteval.data_loader.zenodo.Catalog.load", return_value=no_checksum):
                out = client.download_subject("sqlite", force=True)

            self.assertEqual(out, data_dir / "subjects" / "sqlite")
            self.assertEqual((out / "config.json").read_text(), '{"origin": "zenodo"}')
            self.assertEqual((built / "config.json").read_text(), '{"origin": "factory"}')
            self.assertTrue((other / "config.json").exists())


if __name__ == "__main__":
    unittest.main()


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
