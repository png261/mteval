"""
Zenodo REST API integration for downloading and syncing MTEval benchmark datasets.
Uses urllib.request (zero extra dependencies) with optional Rich progress bar.
"""

import os
import json
import tarfile
import urllib.request
import urllib.error
from pathlib import Path
from typing import Optional

from mteval.exceptions import ZenodoDownloadError
from mteval.data_loader.cache import get_cache_dir, get_subject_dir

DEFAULT_ZENODO_RECORD = "24424157" # Official MTEval Zenodo Deposit
ZENODO_PROD_API = "https://zenodo.org/api"
ZENODO_SANDBOX_API = "https://sandbox.zenodo.org/api"

class ZenodoClient:
    """Client for downloading benchmark datasets from Zenodo."""
    
    def __init__(self, token: Optional[str] = None, use_sandbox: bool = False):
        self.token = token or os.environ.get("ZENODO_TOKEN")
        self.base_url = ZENODO_SANDBOX_API if use_sandbox else ZENODO_PROD_API
        self.headers = {}
        if self.token:
            self.headers["Authorization"] = f"Bearer {self.token}"

    def download_dataset(self, record_id: str = DEFAULT_ZENODO_RECORD, target_dir: Optional[Path] = None) -> Path:
        """
        Download and unpack a dataset archive from Zenodo into target_dir (default: local cache).
        """
        dest_dir = target_dir or get_cache_dir()
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        # 1. Query Zenodo deposit record
        record_url = f"{self.base_url}/deposit/depositions/{record_id}"
        req = urllib.request.Request(record_url, headers=self.headers)
        try:
            with urllib.request.urlopen(req) as resp:
                record_data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                # Fallback to public records API
                pub_req = urllib.request.Request(f"{self.base_url}/records/{record_id}", headers=self.headers)
                try:
                    with urllib.request.urlopen(pub_req) as pub_resp:
                        record_data = json.loads(pub_resp.read().decode())
                except Exception as ex:
                    raise ZenodoDownloadError(f"Failed to fetch record {record_id} from Zenodo: {ex}")
            else:
                raise ZenodoDownloadError(f"HTTP {e.code} querying Zenodo record {record_id}: {e.read().decode()}")
        except Exception as e:
            raise ZenodoDownloadError(f"Connection error to Zenodo: {e}")

        files = record_data.get("files", [])
        if not files:
            raise ZenodoDownloadError(f"Record {record_id} has no attached files.")

        # 2. Download files
        for file_info in files:
            filename = file_info.get("filename") or file_info.get("key")
            download_link = file_info.get("links", {}).get("download") or f"{record_url}/files/{filename}/content"
            
            out_path = dest_dir / filename
            print(f"[*] Downloading {filename} from Zenodo...")
            
            dl_req = urllib.request.Request(download_link, headers=self.headers)
            with urllib.request.urlopen(dl_req) as stream, open(out_path, "wb") as f:
                while chunk := stream.read(65536):
                    f.write(chunk)

            # 3. Extract if tar.gz
            if filename.endswith(".tar.gz") or filename.endswith(".tgz"):
                print(f"[*] Extracting {filename} into {dest_dir}...")
                with tarfile.open(out_path, "r:gz") as tar:
                    tar.extractall(path=dest_dir)
                out_path.unlink() # Cleanup archive after unpack

        return dest_dir

    def fetch_subject(self, subject_id: str, record_id: str = DEFAULT_ZENODO_RECORD) -> Path:
        """Ensure a subject is downloaded and cached locally."""
        subj_dir = get_subject_dir(subject_id)
        if not subj_dir.exists():
            self.download_dataset(record_id=record_id)
        if not subj_dir.exists():
            raise ZenodoDownloadError(f"Subject '{subject_id}' not found in downloaded dataset.")
        return subj_dir
