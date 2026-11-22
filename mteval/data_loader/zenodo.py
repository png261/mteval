"""
Zenodo REST API integration for downloading and syncing MTEval benchmark datasets.
Supports atomic per-subject downloads, tier/domain filters, and catalog syncing.
Uses urllib.request (zero extra dependencies).
"""

import os
import json
import tarfile
import urllib.request
import urllib.error
from pathlib import Path
from typing import Optional, List, Dict, Any

from mteval.exceptions import ZenodoDownloadError
from mteval.data_loader.cache import get_cache_dir, get_subject_dir, is_subject_cached
from mteval.data_loader.catalog import Catalog
from mteval.data_loader.integrity import verify_manifest

DEFAULT_ZENODO_RECORD = "24424157" # Official MTEval Zenodo Deposit
ZENODO_PROD_API = "https://zenodo.org/api"
ZENODO_SANDBOX_API = "https://sandbox.zenodo.org/api"

def _sha256(path: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def safe_extract(tar_path: Path, dest: Path) -> None:
    """Extract a tarball without letting any member escape `dest` (absolute paths, `..`, links outside)."""
    dest = Path(dest).resolve()
    with tarfile.open(tar_path, "r:gz") as tar:
        if hasattr(tarfile, "data_filter"):
            tar.extractall(path=dest, filter="data")
            return
        for m in tar.getmembers():
            target = (dest / m.name).resolve()
            if dest != target and dest not in target.parents:
                raise ZenodoDownloadError(f"Refusing to extract '{m.name}': outside {dest}")
            if m.issym() or m.islnk():
                raise ZenodoDownloadError(f"Refusing to extract link '{m.name}'")
        tar.extractall(path=dest)


class ZenodoClient:
    """Client for downloading benchmark datasets and atomic subject packages from Zenodo."""
    
    def __init__(self, token: Optional[str] = None, use_sandbox: bool = False):
        self.token = token or os.environ.get("ZENODO_TOKEN") or os.environ.get("ZENODO_ACCESS_TOKEN")
        self.base_url = ZENODO_SANDBOX_API if use_sandbox else ZENODO_PROD_API
        self.headers = {"User-Agent": "MTEval/1.0 (Mozilla/5.0; Academic Research Benchmark)"}
        if self.token:
            self.headers["Authorization"] = f"Bearer {self.token}"

    def get_record_files(self, record_id: str = DEFAULT_ZENODO_RECORD) -> List[Dict[str, Any]]:
        """Fetch file metadata list from a Zenodo record/deposition."""
        record_url = f"{self.base_url}/deposit/depositions/{record_id}"
        req = urllib.request.Request(record_url, headers=self.headers)
        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode())
                return data.get("files", [])
        except urllib.error.HTTPError as e:
            if e.code in (404, 403):
                # Fallback to public records endpoint
                pub_url = f"{self.base_url}/records/{record_id}"
                pub_req = urllib.request.Request(pub_url, headers=self.headers)
                try:
                    with urllib.request.urlopen(pub_req) as pub_resp:
                        data = json.loads(pub_resp.read().decode())
                        return data.get("files", [])
                except Exception as ex:
                    raise ZenodoDownloadError(f"Failed to fetch record {record_id} from Zenodo: {ex}")
            raise ZenodoDownloadError(f"HTTP {e.code} querying Zenodo record {record_id}: {e.read().decode()}")
        except Exception as e:
            raise ZenodoDownloadError(f"Connection error to Zenodo: {e}")

    def download_file_stream(self, download_url: str, dest_path: Path):
        """Download a file with streaming chunks."""
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(download_url, headers=self.headers)
        with urllib.request.urlopen(req) as stream, open(dest_path, "wb") as f:
            while chunk := stream.read(65536):
                f.write(chunk)

    def download_subject(
        self,
        subject_id: str,
        record_id: str = DEFAULT_ZENODO_RECORD,
        target_dir: Optional[Path] = None,
        force: bool = False
    ) -> Path:
        """
        Download and unpack a single subject's atomic package from Zenodo.
        """
        sid = subject_id.lower()
        subj_dir = target_dir or get_subject_dir(sid)
        
        if is_subject_cached(sid) and not force:
            print(f"[✓] Subject '{sid}' is already cached at {subj_dir}")
            return subj_dir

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

        # No fallback to "any tarball": that silently installed another subject's data under this name.
        if not matched_file:
            raise ZenodoDownloadError(
                f"Package '{tarball_name}' for subject '{sid}' is not on Zenodo record {record_id}."
            )

        links = matched_file.get("links", {})
        download_url = (
            links.get("download")
            or links.get("content")
            or links.get("self")
            or f"{self.base_url}/deposit/depositions/{record_id}/files/{matched_file.get('id')}/content"
        )
        temp_tar = get_cache_dir() / f"tmp_{tarball_name}"
        
        print(f"[*] Downloading atomic package '{tarball_name}' for subject '{sid}'...")
        self.download_file_stream(download_url, temp_tar)

        expected = (meta or {}).get("sha256")
        if expected:
            actual = _sha256(temp_tar)
            if actual != expected:
                temp_tar.unlink()
                raise ZenodoDownloadError(
                    f"SHA-256 of '{tarball_name}' is {actual}, catalog says {expected}; package rejected."
                )
        else:
            print(f"[!] Catalog has no sha256 for '{sid}': package integrity cannot be checked.")

        print(f"[*] Extracting package into {subj_dir.parent}...")
        subj_dir.mkdir(parents=True, exist_ok=True)
        safe_extract(temp_tar, subj_dir.parent)
        
        if temp_tar.exists():
            temp_tar.unlink()

        # Check if extracted directly or inside a nested 'subjects/<sid>' directory
        nested_dir = subj_dir.parent / "subjects" / sid
        if nested_dir.exists() and nested_dir != subj_dir:
            import shutil
            for item in nested_dir.iterdir():
                dest = subj_dir / item.name
                if dest.exists():
                    if dest.is_dir():
                        shutil.rmtree(dest)
                    else:
                        dest.unlink()
                shutil.move(str(item), str(subj_dir))
            shutil.rmtree(subj_dir.parent / "subjects", ignore_errors=True)

        extracted_dir = get_subject_dir(sid)
        if not extracted_dir.exists() or not any(extracted_dir.iterdir()):
            extracted_dir = subj_dir

        # Verify the manifest shipped in the package (an error, not a warning)
        if (extracted_dir / "MANIFEST.sha256").exists():
            is_valid, errors = verify_manifest(extracted_dir)
            if not is_valid:
                raise ZenodoDownloadError(f"MANIFEST.sha256 check failed for '{sid}': {errors}")

        print(f"[✓] Successfully downloaded and cached '{sid}' at {extracted_dir}")
        return extracted_dir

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
        dest_dir = target_dir or get_cache_dir()
        dest_dir.mkdir(parents=True, exist_ok=True)
        files = self.get_record_files(record_id)
        if not files:
            raise ZenodoDownloadError(f"Record {record_id} has no attached files.")
        for file_info in files:
            filename = file_info.get("filename") or file_info.get("key")
            download_link = file_info.get("links", {}).get("download") or f"{self.base_url}/deposit/depositions/{record_id}/files/{file_info.get('id')}/content"
            out_path = dest_dir / filename
            print(f"[*] Downloading {filename}...")
            self.download_file_stream(download_link, out_path)
            if filename.endswith(".tar.gz") or filename.endswith(".tgz"):
                safe_extract(out_path, dest_dir)
                out_path.unlink()
        return dest_dir

    def fetch_subject(self, subject_id: str, record_id: str = DEFAULT_ZENODO_RECORD) -> Path:
        """Ensure a subject is downloaded and cached locally."""
        if not is_subject_cached(subject_id):
            return self.download_subject(subject_id, record_id=record_id)
        return get_subject_dir(subject_id)
