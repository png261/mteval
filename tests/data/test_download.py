import hashlib
import io
import tarfile
import httpx
import pytest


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


def test_download_accepts_package_wrapped_in_one_folder(tmp_path, monkeypatch):
    """Published v1 packages unpack to <package>/subject_meta.json, not <sid>/."""
    tb = _tarball({"mteval_sqlite_v1/subject_meta.json": b"{}", "mteval_sqlite_v1/data.txt": b"payload"})
    client, _ = _client(tmp_path, monkeypatch, tb)
    path = client.download_subject("sqlite", record_id="1")
    assert (path / "subject_meta.json").exists()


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


def test_download_accepts_file_matching_record_when_catalog_pin_is_stale(tmp_path, monkeypatch, capsys):
    """A package re-uploaded after catalog.json was written: the record's md5 decides, the stale pin is reported."""
    tb = _tarball(GOOD)
    client, _ = _client(tmp_path, monkeypatch, tb, record_md5=hashlib.md5(tb).hexdigest(), catalog_md5="0" * 32)
    out = client.download_subject("sqlite", record_id="1")
    assert (out / "data.txt").read_bytes() == b"payload"
    assert "differs from the Zenodo record" in capsys.readouterr().out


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
