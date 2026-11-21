#!/usr/bin/env python3
"""
zenodo_test_deposit.py
Tool to create a private/restricted test dataset on Zenodo (or Zenodo Sandbox).
"""

import os
import sys
import json
import urllib.request
import urllib.error

SANDBOX_URL = "https://sandbox.zenodo.org/api"
PROD_URL = "https://zenodo.org/api"

def create_private_deposit(token: str, tar_path: str, use_sandbox: bool = True):
    base_url = SANDBOX_URL if use_sandbox else PROD_URL
    print(f"[*] Target Zenodo Environment: {'SANDBOX (Safe Testing)' if use_sandbox else 'PRODUCTION'}")
    print(f"[*] Base API: {base_url}")
    print(f"[*] Dataset File: {tar_path} ({os.path.getsize(tar_path) / 1024:.1f} KB)")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Step 1: Create an empty deposition
    print("\n[1/3] Creating new draft deposition...")
    req = urllib.request.Request(
        f"{base_url}/deposit/depositions",
        data=b"{}",
        headers=headers,
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req) as resp:
            dep_data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        err_msg = e.read().decode()
        print(f"[-] Error creating deposition (HTTP {e.code}): {err_msg}")
        return None

    dep_id = dep_data["id"]
    bucket_url = dep_data["links"]["bucket"]
    html_url = dep_data["links"]["html"]
    print(f"[+] Deposition created! ID: {dep_id}")
    print(f"    Manage URL: {html_url}")
    print(f"    Bucket URL: {bucket_url}")

    # Step 2: Upload dataset archive to bucket
    filename = os.path.basename(tar_path)
    print(f"\n[2/3] Uploading {filename} to Zenodo bucket...")
    upload_url = f"{bucket_url}/{filename}"
    
    with open(tar_path, "rb") as f:
        file_bytes = f.read()

    upload_req = urllib.request.Request(
        upload_url,
        data=file_bytes,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/octet-stream"
        },
        method="PUT"
    )

    try:
        with urllib.request.urlopen(upload_req) as resp:
            upload_resp = json.loads(resp.read().decode())
            print(f"[+] Upload success! File key: {upload_resp.get('key')}, Size: {upload_resp.get('size')} bytes")
    except urllib.error.HTTPError as e:
        print(f"[-] Error uploading file (HTTP {e.code}): {e.read().decode()}")
        return None

    # Step 3: Set Metadata to RESTRICTED (Private)
    print("\n[3/3] Setting dataset metadata (RESTRICTED mode)...")
    metadata_payload = {
        "metadata": {
            "title": "MTEval Benchmark: Multi-Scale Metamorphic Testing Adequacy Dataset (Private Test)",
            "upload_type": "dataset",
            "description": "Private test archive for MTEval benchmark containing 49 real defects, Noether meta-patterns, and deep execution telemetry.",
            "creators": [
                {
                    "name": "Nhom KHMT:05",
                    "affiliation": "MTEval Research Team"
                }
            ],
            "access_right": "restricted",
            "access_conditions": "Private access for MTEval evaluation and peer review."
        }
    }

    meta_req = urllib.request.Request(
        f"{base_url}/deposit/depositions/{dep_id}",
        data=json.dumps(metadata_payload).encode(),
        headers=headers,
        method="PUT"
    )

    try:
        with urllib.request.urlopen(meta_req) as resp:
            final_resp = json.loads(resp.read().decode())
            print("[+] Metadata updated successfully!")
            print(f"\n" + "="*70)
            print("SUCCESS: PRIVATE ZENODO DATASET DEPOSIT CREATED!")
            print("="*70)
            print(f"Deposit ID:       {dep_id}")
            print(f"Status:           DRAFT & RESTRICTED (100% Private, not public)")
            print(f"Web Dashboard:    {html_url}")
            print(f"File Attached:    {filename}")
            print("="*70)
            return final_resp
    except urllib.error.HTTPError as e:
        print(f"[-] Error setting metadata (HTTP {e.code}): {e.read().decode()}")
        return None

if __name__ == "__main__":
    token = os.environ.get("ZENODO_TOKEN")
    if not token and len(sys.argv) > 1:
        token = sys.argv[1]

    tar_path = "mteval_test_dataset.tar.gz"
    if not os.path.exists(tar_path):
        print(f"[-] Error: {tar_path} not found. Run packaging first.")
        sys.exit(1)

    if not token:
        print("="*70)
        print("MTEVAL ZENODO PRIVATE TEST DEPOSIT TOOL")
        print("="*70)
        print("To create a private dataset on Zenodo, you need a Personal Access Token.")
        print("\nHOW TO GET A TEST TOKEN IN 30 SECONDS (FREE ON ZENODO SANDBOX):")
        print("1. Open: https://sandbox.zenodo.org")
        print("2. Click 'Log in' -> Log in with your GitHub account.")
        print("3. Go to: Settings -> Applications -> Personal access tokens")
        print("   Direct link: https://sandbox.zenodo.org/account/settings/applications/tokens/new/")
        print("4. Check 'deposit:write' and 'deposit:actions', then click 'Create'.")
        print("\nOnce you have the token, run:")
        print("   export ZENODO_TOKEN=\"your_token_here\"")
        print("   python3 zenodo_test_deposit.py")
        print("OR:")
        print("   python3 zenodo_test_deposit.py your_token_here")
        print("="*70)
        sys.exit(0)

    create_private_deposit(token, tar_path, use_sandbox=False)
