"""
Zenodo Uploader Engine for MTEval Datasets.
Supports atomic and multi-part streaming uploads of benchmark packages (.tar.gz)
to Zenodo (Production or Sandbox) with automated metadata registration (httpx).
"""

import os
from pathlib import Path
from typing import Iterator, Optional, List, Dict, Any
from urllib.parse import quote

import httpx

ZENODO_PROD_URL = "https://zenodo.org/api"
ZENODO_SANDBOX_URL = "https://sandbox.zenodo.org/api"
UPLOAD_TIMEOUT = httpx.Timeout(30.0, read=600.0, write=600.0)


def _iter_file(path: Path, chunk_size: int = 1 << 20) -> Iterator[bytes]:
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            yield chunk


class ZenodoUploader:
    """Manages dataset depositions and uploads to Zenodo."""

    _transport: Optional[httpx.BaseTransport] = None  # injectable for tests

    def __init__(self, token: Optional[str] = None, use_sandbox: bool = False,
                 transport: Optional[httpx.BaseTransport] = None):
        self.token = token or os.environ.get("ZENODO_TOKEN")
        self.use_sandbox = use_sandbox
        self.base_url = ZENODO_SANDBOX_URL if use_sandbox else ZENODO_PROD_URL
        self._transport = transport

    def _client(self) -> httpx.Client:
        return httpx.Client(timeout=UPLOAD_TIMEOUT, follow_redirects=True, transport=self._transport)

    @property
    def headers(self) -> Dict[str, str]:
        if not self.token:
            raise ValueError(
                "ZENODO_TOKEN is required to deposit files on Zenodo.\n"
                "Please set it with: export ZENODO_TOKEN=\"your_token\" or pass --token <token>.\n"
                "Generate a token at: https://zenodo.org/account/settings/applications/tokens/new/ "
                "(or https://sandbox.zenodo.org/account/settings/applications/tokens/new/)"
            )
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

    def create_deposition(
        self,
        title: str = "MTEval Benchmark: Multi-Scale Metamorphic Testing Adequacy Dataset",
        description: str = "Standardized benchmark dataset for metamorphic testing adequacy criteria evaluation.",
        access_right: str = "open",
        creators: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """Create a new deposition draft on Zenodo."""
        print(f"[*] Connecting to Zenodo ({'SANDBOX' if self.use_sandbox else 'PRODUCTION'})...")
        print(f"[*] Creating new deposition: '{title}'...")

        if creators is None:
            creators = [{"name": "Phan, Ngoc-Gia", "affiliation": "HUST"}]

        payload = {
            "metadata": {
                "title": title,
                "upload_type": "dataset",
                "description": description,
                "creators": creators,
                "access_right": access_right,
                "license": "Apache-2.0"
            }
        }

        with self._client() as client:
            resp = client.post(f"{self.base_url}/deposit/depositions", json=payload, headers=self.headers)
        if resp.status_code >= 400:
            raise RuntimeError(f"HTTP {resp.status_code} creating deposition: {resp.text}")
        data = resp.json()
        print(f"[+] Deposition created! ID: {data['id']}")
        print(f"    Web Dashboard: {data.get('links', {}).get('html')}")
        print(f"    Bucket URL:    {data.get('links', {}).get('bucket')}")
        return data

    def upload_file(self, bucket_url: str, file_path: Path) -> Dict[str, Any]:
        """Stream a file to the Zenodo deposition bucket (never loaded into memory)."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        filename = path.name
        size = path.stat().st_size
        print(f"[*] Uploading '{filename}' ({size / (1024 * 1024):.2f} MB) to Zenodo bucket...")

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/octet-stream",
            "Content-Length": str(size),
        }
        with self._client() as client:
            resp = client.put(f"{bucket_url}/{quote(filename)}", content=_iter_file(path), headers=headers)
        if resp.status_code >= 400:
            raise RuntimeError(f"HTTP {resp.status_code} uploading file {filename}: {resp.text}")
        res = resp.json()
        print(f"[✓] Upload completed: {filename} (Checksum: {res.get('checksum')})")
        return res

    def deposit_packages(
        self,
        files: List[Path],
        deposition_id: Optional[str] = None,
        publish: bool = False
    ) -> Dict[str, Any]:
        """End-to-end deposit and upload of one or more dataset tarballs."""
        if deposition_id:
            with self._client() as client:
                resp = client.get(f"{self.base_url}/deposit/depositions/{deposition_id}", headers=self.headers)
            if resp.status_code >= 400:
                raise RuntimeError(f"HTTP {resp.status_code} reading deposition {deposition_id}: {resp.text}")
            dep_data = resp.json()
        else:
            dep_data = self.create_deposition()

        bucket_url = dep_data.get("links", {}).get("bucket")
        if not bucket_url:
            raise RuntimeError("Deposition does not contain a bucket upload URL.")

        uploaded = []
        for f in files:
            uploaded.append(self.upload_file(bucket_url, f))

        dep_id = dep_data["id"]
        html_url = dep_data.get("links", {}).get("html")

        if publish:
            print(f"[*] Publishing deposition {dep_id}...")
            with self._client() as client:
                resp = client.post(f"{self.base_url}/deposit/depositions/{dep_id}/actions/publish", headers=self.headers)
            if resp.status_code >= 400:
                raise RuntimeError(f"HTTP {resp.status_code} publishing deposition {dep_id}: {resp.text}")
            dep_data = resp.json()
            print(f"[✓] Deposition officially PUBLISHED! DOI: {dep_data.get('doi')}")

        print("\n" + "=" * 70)
        print("ZENODO DEPOSIT SUMMARY")
        print("=" * 70)
        print(f"Deposition ID:   {dep_id}")
        print(f"Status:          {'PUBLISHED' if publish else 'DRAFT (Ready for review)'}")
        print(f"Web Dashboard:   {html_url}")
        print(f"Files Uploaded:  {len(uploaded)}")
        for u in uploaded:
            print(f"  - {u.get('key')} ({int(u.get('size', 0)) / (1024*1024):.2f} MB)")
        print("=" * 70)
        return dep_data
