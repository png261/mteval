"""
Zenodo Uploader Engine for MTEval Datasets.
Supports atomic and multi-part streaming uploads of benchmark packages (.tar.gz)
to Zenodo (Production or Sandbox) with automated metadata registration.
"""

import os
import sys
import json
import urllib.request
import urllib.error
from pathlib import Path
from typing import Optional, List, Dict, Any

ZENODO_PROD_URL = "https://zenodo.org/api"
ZENODO_SANDBOX_URL = "https://sandbox.zenodo.org/api"

class ZenodoUploader:
    """Manages dataset depositions and uploads to Zenodo."""

    def __init__(self, token: Optional[str] = None, use_sandbox: bool = False):
        self.token = token or os.environ.get("ZENODO_TOKEN")
        self.use_sandbox = use_sandbox
        self.base_url = ZENODO_SANDBOX_URL if use_sandbox else ZENODO_PROD_URL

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

        req = urllib.request.Request(
            f"{self.base_url}/deposit/depositions",
            data=json.dumps(payload).encode("utf-8"),
            headers=self.headers,
            method="POST"
        )

        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode())
                print(f"[+] Deposition created! ID: {data['id']}")
                print(f"    Web Dashboard: {data.get('links', {}).get('html')}")
                print(f"    Bucket URL:    {data.get('links', {}).get('bucket')}")
                return data
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode()
            raise RuntimeError(f"HTTP {e.code} creating deposition: {err_msg}")

    def upload_file(self, bucket_url: str, file_path: Path) -> Dict[str, Any]:
        """Upload a file directly to the Zenodo deposition bucket."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        filename = path.name
        size_mb = path.stat().st_size / (1024 * 1024)
        print(f"[*] Uploading '{filename}' ({size_mb:.2f} MB) to Zenodo bucket...")

        upload_url = f"{bucket_url}/{filename}"
        with open(path, "rb") as f:
            file_data = f.read()

        req = urllib.request.Request(
            upload_url,
            data=file_data,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/octet-stream"
            },
            method="PUT"
        )

        try:
            with urllib.request.urlopen(req) as resp:
                res = json.loads(resp.read().decode())
                print(f"[✓] Upload completed: {filename} (Checksum: {res.get('checksum')})")
                return res
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"HTTP {e.code} uploading file {filename}: {e.read().decode()}")

    def deposit_packages(
        self,
        files: List[Path],
        deposition_id: Optional[str] = None,
        publish: bool = False
    ) -> Dict[str, Any]:
        """End-to-end deposit and upload of one or more dataset tarballs."""
        if deposition_id:
            # Lookup existing deposition
            req = urllib.request.Request(
                f"{self.base_url}/deposit/depositions/{deposition_id}",
                headers=self.headers
            )
            with urllib.request.urlopen(req) as resp:
                dep_data = json.loads(resp.read().decode())
        else:
            dep_data = self.create_deposition()

        bucket_url = dep_data.get("links", {}).get("bucket")
        if not bucket_url:
            raise RuntimeError("Deposition does not contain a bucket upload URL.")

        uploaded = []
        for f in files:
            res = self.upload_file(bucket_url, f)
            uploaded.append(res)

        dep_id = dep_data["id"]
        html_url = dep_data.get("links", {}).get("html")

        if publish:
            print(f"[*] Publishing deposition {dep_id}...")
            pub_req = urllib.request.Request(
                f"{self.base_url}/deposit/depositions/{dep_id}/actions/publish",
                headers=self.headers,
                method="POST"
            )
            with urllib.request.urlopen(pub_req) as resp:
                dep_data = json.loads(resp.read().decode())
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
