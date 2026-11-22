"""Download safety (offline, mocked Zenodo): checksum before extraction, no wrong-subject fallback, no tar escape."""

import hashlib
import io
import os
import shutil
import tarfile
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from mteval.data_loader import zenodo
from mteval.exceptions import ZenodoDownloadError


def make_tar(path: Path, members: dict) -> str:
    with tarfile.open(path, "w:gz") as tar:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return hashlib.sha256(path.read_bytes()).hexdigest()


class FakeCatalog:
    def __init__(self, meta):
        self.meta = meta

    def get_subject(self, sid):
        return self.meta.get(sid)


class ZenodoDownloadTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.cache = self.tmp / "cache"
        self.env = mock.patch.dict(os.environ, {"MTEVAL_DATA_DIR": str(self.cache)})
        self.env.start()
        self.srv = self.tmp / "srv"
        self.srv.mkdir()

    def tearDown(self):
        self.env.stop()

    def run_download(self, sid, files, meta):
        client = zenodo.ZenodoClient(token=None)
        listing = [{"filename": n, "links": {"download": str(self.srv / n)}} for n in files]
        with mock.patch.object(client, "get_record_files", return_value=listing), \
             mock.patch.object(client, "download_file_stream", side_effect=lambda u, d: shutil.copy(u, d)), \
             mock.patch.object(zenodo.Catalog, "load", return_value=FakeCatalog(meta)), \
             redirect_stdout(io.StringIO()):
            return client.download_subject(sid, target_dir=self.cache / "subjects" / sid, force=True)

    def test_no_fallback_to_another_subject(self):
        sha = make_tar(self.srv / "tvm.tar.gz", {"tvm/pairs.json": b"[]"})
        meta = {"cvc4": {"tarball": "cvc4.tar.gz"}, "tvm": {"tarball": "tvm.tar.gz", "sha256": sha}}
        with self.assertRaises(ZenodoDownloadError):
            self.run_download("cvc4", ["tvm.tar.gz"], meta)

    def test_checksum_mismatch_is_rejected_before_extraction(self):
        make_tar(self.srv / "tvm.tar.gz", {"tvm/pairs.json": b"[]"})
        with self.assertRaises(ZenodoDownloadError):
            self.run_download("tvm", ["tvm.tar.gz"], {"tvm": {"tarball": "tvm.tar.gz", "sha256": "0" * 64}})
        self.assertFalse((self.cache / "subjects" / "tvm" / "pairs.json").exists())

    def test_member_outside_destination_is_not_written(self):
        sha = make_tar(self.srv / "tvm.tar.gz", {"../../escaped.txt": b"x", "tvm/pairs.json": b"[]"})
        try:
            self.run_download("tvm", ["tvm.tar.gz"], {"tvm": {"tarball": "tvm.tar.gz", "sha256": sha}})
        except (ZenodoDownloadError, tarfile.TarError):
            pass
        self.assertFalse((self.tmp / "escaped.txt").exists())
        self.assertFalse((self.cache.parent / "escaped.txt").exists())

    def test_valid_package_is_installed(self):
        sha = make_tar(self.srv / "tvm.tar.gz", {"tvm/pairs.json": b"[]"})
        out = self.run_download("tvm", ["tvm.tar.gz"], {"tvm": {"tarball": "tvm.tar.gz", "sha256": sha}})
        self.assertTrue((Path(out) / "pairs.json").exists())


if __name__ == "__main__":
    unittest.main()
