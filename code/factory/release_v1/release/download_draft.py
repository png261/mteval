"""Level A test, step 1: download the schema-v1 packages from the Zenodo draft like a new user would.
Token on stdin only. usage: python -I download.py DEPOSITION OUT_DIR [FILE_NAME ...] (default: every mteval_* file)"""
import hashlib
import json
import os
import sys
import urllib.request

dep, out, only = sys.argv[1], sys.argv[2], set(sys.argv[3:])
tok = sys.stdin.readline().strip()
H = {"Authorization": f"Bearer {tok}"}
req = urllib.request.Request(f"https://zenodo.org/api/deposit/depositions/{dep}", headers=H)
with urllib.request.urlopen(req, timeout=120) as r:
    d = json.load(r)
os.makedirs(out, exist_ok=True)
for f in d["files"]:
    name = f["filename"]
    if not name.startswith("mteval_") or (only and name not in only):
        continue
    dst = os.path.join(out, name)
    h = hashlib.md5()
    with urllib.request.urlopen(urllib.request.Request(f["links"]["download"], headers=H), timeout=3600) as r, \
            open(dst, "wb") as w:
        for chunk in iter(lambda: r.read(1 << 20), b""):
            h.update(chunk)
            w.write(chunk)
    ok = h.hexdigest() == f["checksum"]
    print(f"{name:30s} {f['filesize']:>11d} md5 {'OK' if ok else 'MISMATCH'}")
    assert ok
