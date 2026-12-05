"""
Zenodo REST API integration for downloading and syncing MTEval benchmark datasets.
Supports atomic per-subject downloads, tier/domain filters, and catalog syncing.

Downloads are streamed with httpx (timeouts, redirects), checked against the checksums
Zenodo and the catalog publish (MD5), extracted with the tarfile "data" filter and the
MANIFEST.sha256 inside the package, and only then moved into the cache.
"""

import os
import shutil
import tarfile
import tempfile
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple

import httpx

from mteval.exceptions import ZenodoDownloadError
from mteval.data_loader.cache import (
    get_cache_dir, get_download_dir, get_subject_dir, is_subject_cached, validate_subject_id,
    _is_valid_subject_dir,
)
from mteval.data_loader.catalog import Catalog
from mteval.data_loader.integrity import compute_md5, verify_manifest

DEFAULT_ZENODO_RECORD = "24424157" # Official MTEval Zenodo Deposit
ZENODO_PROD_API = "https://zenodo.org/api"
ZENODO_SANDBOX_API = "https://sandbox.zenodo.org/api"
DEFAULT_TIMEOUT = httpx.Timeout(30.0, read=120.0)


def safe_extractall(tar: tarfile.TarFile, dest: Path) -> None:
    """
    Extract a tarball without trusting it: no absolute paths, no '..', no links or devices.
    Uses the stdlib "data" filter when available (3.12+, security backports), else checks manually.
    """
    dest = Path(dest)
    if hasattr(tarfile, "data_filter"):
        try:
            tar.extractall(dest, filter="data")
        except tarfile.FilterError as e:
            raise ZenodoDownloadError(f"Unsafe archive rejected: {e}")
        return
    root = dest.resolve()
    for m in tar.getmembers():
        target = (root / m.name).resolve()
        if not target.is_relative_to(root) or m.issym() or m.islnk() or m.isdev():
            raise ZenodoDownloadError(f"Unsafe archive member rejected: {m.name}")
    tar.extractall(dest)


def _md5_values(file_info: Optional[Dict[str, Any]], meta: Optional[Dict[str, Any]]) -> Tuple[Optional[str], Optional[str]]:
    """MD5 published for a package: (Zenodo record entry, catalog). None where absent."""
    record = None
    if file_info:
        chk = str(file_info.get("checksum") or "")
        if chk.startswith("md5:"):
            chk = chk[4:]
        if chk and ":" not in chk:
            record = chk.lower()
    catalog = str(meta["md5"]).lower() if meta and meta.get("md5") else None
    return record, catalog


def _find_subject_root(extract_dir: Path, sid: str) -> Optional[Path]:
    """Locate the subject folder in an extracted package (<sid>/, subjects/<sid>/ or the root itself)."""
    for cand in (extract_dir / sid, extract_dir / "subjects" / sid, extract_dir):
        if _is_valid_subject_dir(cand):
            return cand
    # Published v1 packages wrap the subject in one folder (e.g. mteval_tcas_v1/).
    children = [c for c in extract_dir.iterdir() if c.is_dir()]
    norm = lambda s: "".join(ch for ch in s.lower() if ch.isalnum())  # noqa: E731
    if len(children) == 1 and norm(sid) in norm(children[0].name) and _is_valid_subject_dir(children[0]):
        return children[0]
    return None


class ZenodoClient:
    """Client for downloading benchmark datasets and atomic subject packages from Zenodo."""

    timeout = DEFAULT_TIMEOUT
    _transport: Optional[httpx.BaseTransport] = None  # injectable for tests

    def __init__(self, token: Optional[str] = None, use_sandbox: bool = False,
                 timeout: Optional[httpx.Timeout] = None, transport: Optional[httpx.BaseTransport] = None):
        self.token = token or os.environ.get("ZENODO_TOKEN") or os.environ.get("ZENODO_ACCESS_TOKEN")
        self.base_url = ZENODO_SANDBOX_API if use_sandbox else ZENODO_PROD_API
        self.headers = {"User-Agent": "MTEval/1.0 (Mozilla/5.0; Academic Research Benchmark)"}
        if self.token:
            self.headers["Authorization"] = f"Bearer {self.token}"
        if timeout is not None:
            self.timeout = timeout
        self._transport = transport

    def _client(self) -> httpx.Client:
        return httpx.Client(headers=self.headers, timeout=self.timeout, follow_redirects=True,
                            transport=self._transport)

    def get_record_files(self, record_id: str = DEFAULT_ZENODO_RECORD) -> List[Dict[str, Any]]:
        """Fetch file metadata list from a Zenodo record/deposition."""
        urls = [f"{self.base_url}/deposit/depositions/{record_id}", f"{self.base_url}/records/{record_id}"]
        try:
            with self._client() as client:
                for i, url in enumerate(urls):
                    resp = client.get(url)
                    # The deposition endpoint needs a token; fall back to the public record.
                    if i == 0 and resp.status_code in (401, 403, 404):
                        continue
                    if resp.status_code >= 400:
                        raise ZenodoDownloadError(
                            f"HTTP {resp.status_code} querying Zenodo record {record_id}: {resp.text[:300]}")
                    return resp.json().get("files", [])
        except httpx.HTTPError as e:
            raise ZenodoDownloadError(f"Connection error to Zenodo: {e}")
        raise ZenodoDownloadError(f"Failed to fetch record {record_id} from Zenodo")

    def download_file_stream(self, download_url: str, dest_path: Path):
        """Download a file with streaming chunks."""
        dest_path = Path(dest_path)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with self._client() as client, client.stream("GET", download_url) as resp:
                if resp.status_code >= 400:
                    raise ZenodoDownloadError(f"HTTP {resp.status_code} downloading {download_url}")
                with open(dest_path, "wb") as f:
                    for chunk in resp.iter_bytes(65536):
                        f.write(chunk)
        except httpx.HTTPError as e:
            raise ZenodoDownloadError(f"Download failed for {download_url}: {e}")

    def _verify_checksum(self, path: Path, file_info: Optional[Dict[str, Any]], meta: Optional[Dict[str, Any]]) -> None:
        # The record's checksum describes the file Zenodo serves now, so it decides. The catalog pin is used only
        # when the record gives none; a catalog pin older than the record (package re-uploaded) is reported.
        record, catalog = _md5_values(file_info, meta)
        expected = record or catalog
        if expected is None:
            print(f"[!] No published checksum for '{path.name}': integrity not verified")
            return
        actual = compute_md5(path)
        if actual != expected:
            src = "Zenodo record" if record else "catalog.json"
            raise ZenodoDownloadError(f"Checksum mismatch for '{path.name}': got md5 {actual}, {src} has {expected}")
        if record and catalog and catalog != record:
            print(f"[!] catalog.json md5 for '{path.name}' ({catalog}) differs from the Zenodo record ({record}): "
                  "the package was re-uploaded after the catalog was written; the file matches the record")

    def download_subject(
        self,
        subject_id: str,
        record_id: str = DEFAULT_ZENODO_RECORD,
        target_dir: Optional[Path] = None,
        force: bool = False
    ) -> Path:
        """
        Download, verify and unpack a single subject's atomic package from Zenodo.
        Nothing reaches the final location unless checksum, archive and manifest checks pass.
        """
        sid = validate_subject_id(subject_id)
        if is_subject_cached(sid) and not force:
            existing = get_subject_dir(sid)
            print(f"[✓] Subject '{sid}' is already cached at {existing}")
            return existing

        # Always write into the cache (or an explicit target), never the repo workspace.
        subj_dir = Path(target_dir) if target_dir else get_download_dir(sid)

        catalog = Catalog.load()
        meta = catalog.get_subject(sid)
        tarball_name = meta.get("tarball", f"{sid}.tar.gz") if meta else f"{sid}.tar.gz"

        files = self.get_record_files(record_id)
        matched_file = None
        for f in files:
            fname = f.get("filename") or f.get("key") or ""
            if fname.lower() == tarball_name.lower():
                matched_file = f
                break

        # Not found directly: look for a multi-subject bundle (verified below to contain this subject)
        bundle = False
        if not matched_file:
            print(f"[!] Atomic package '{tarball_name}' not found on Zenodo deposit.")
            print("[*] Checking for fallback bundle archive...")
            for f in files:
                fname = f.get("filename") or f.get("key") or ""
                if fname.endswith(".tar.gz") or fname.endswith(".tgz"):
                    matched_file, tarball_name, bundle = f, fname, True
                    break

        if not matched_file:
            raise ZenodoDownloadError(f"Could not find package for subject '{sid}' on Zenodo record {record_id}.")

        links = matched_file.get("links", {})
        download_url = (
            links.get("download")
            or links.get("content")
            or links.get("self")
            or f"{self.base_url}/deposit/depositions/{record_id}/files/{matched_file.get('id')}/content"
        )

        work = Path(tempfile.mkdtemp(prefix="mteval_dl_", dir=get_cache_dir()))
        try:
            tar_path = work / Path(tarball_name).name
            print(f"[*] Downloading package '{tarball_name}' for subject '{sid}'...")
            self.download_file_stream(download_url, tar_path)
            # A bundle is not the subject's own package: only the record's checksum applies to it.
            self._verify_checksum(tar_path, matched_file, None if bundle else meta)

            extract_dir = work / "extract"
            extract_dir.mkdir()
            print("[*] Extracting package...")
            try:
                with tarfile.open(tar_path, "r:gz") as tar:
                    safe_extractall(tar, extract_dir)
            except (tarfile.TarError, OSError) as e:
                raise ZenodoDownloadError(f"Cannot extract '{tarball_name}': {e}")

            src = _find_subject_root(extract_dir, sid)
            if src is None:
                raise ZenodoDownloadError(
                    f"Package '{tarball_name}' does not contain a valid subject '{sid}' "
                    f"(no config.json / subject_meta.json found)")

            if (src / "MANIFEST.sha256").exists():
                ok, errors = verify_manifest(src)
                if not ok:
                    raise ZenodoDownloadError(f"Integrity check failed for '{sid}': {errors}")

            if subj_dir.exists():
                if not _is_valid_subject_dir(subj_dir):
                    raise ZenodoDownloadError(f"Refusing to replace existing non-subject directory {subj_dir}")
                shutil.rmtree(subj_dir)
            subj_dir.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(subj_dir))
        finally:
            shutil.rmtree(work, ignore_errors=True)

        print(f"[✓] Successfully downloaded and cached '{sid}' at {subj_dir}")
        return subj_dir

    def download_filtered(
        self,
        tier: Optional[str] = None,
        domain: Optional[str] = None,
        all_subjects: bool = False,
        record_id: str = DEFAULT_ZENODO_RECORD,
        force: bool = False
    ) -> List[Path]:
        """
        Download multiple subjects based on tier, domain, or --all.
        """
        catalog = Catalog.load()
        if all_subjects:
            targets = list(catalog.subjects.keys())
        else:
            filtered = catalog.filter_subjects(tier=tier, domain=domain)
            targets = [s["id"] for s in filtered]

        if not targets:
            print(f"[-] No subjects matched filter (tier={tier}, domain={domain}).")
            return []

        print(f"[*] Found {len(targets)} matching subjects: {targets}")
        paths = []
        for sid in targets:
            try:
                p = self.download_subject(sid, record_id=record_id, force=force)
                paths.append(p)
            except Exception as e:
                print(f"[✗] Failed to download '{sid}': {e}")
        return paths

    def download_dataset(self, record_id: str = DEFAULT_ZENODO_RECORD, target_dir: Optional[Path] = None) -> Path:
        """Download and unpack legacy monolithic archive."""
        dest_dir = Path(target_dir) if target_dir else get_cache_dir()
        dest_dir.mkdir(parents=True, exist_ok=True)
        files = self.get_record_files(record_id)
        if not files:
            raise ZenodoDownloadError(f"Record {record_id} has no attached files.")
        for file_info in files:
            raw_name = file_info.get("filename") or file_info.get("key")
            if not raw_name:
                raise ZenodoDownloadError(f"Record {record_id} lists a file without a name")
            filename = Path(raw_name).name  # never trust remote paths
            download_link = file_info.get("links", {}).get("download") or f"{self.base_url}/deposit/depositions/{record_id}/files/{file_info.get('id')}/content"
            out_path = dest_dir / filename
            print(f"[*] Downloading {filename}...")
            self.download_file_stream(download_link, out_path)
            self._verify_checksum(out_path, file_info, None)
            if filename.endswith(".tar.gz") or filename.endswith(".tgz"):
                with tarfile.open(out_path, "r:gz") as tar:
                    safe_extractall(tar, dest_dir)
                out_path.unlink()
        return dest_dir

    def fetch_subject(self, subject_id: str, record_id: str = DEFAULT_ZENODO_RECORD) -> Path:
        """Ensure a subject is downloaded and cached locally."""
        if not is_subject_cached(subject_id):
            return self.download_subject(subject_id, record_id=record_id)
        return get_subject_dir(subject_id)
