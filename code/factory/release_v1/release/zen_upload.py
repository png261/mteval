#!/usr/bin/env python3
"""Zenodo draft helper. Token is read from stdin (never argv/disk).
usage: zen_upload.py info DEP_ID | zen_upload.py put DEP_ID FILE EXPECTED_MD5 | zen_upload.py desc DEP_ID NEW_DESC_FILE"""
import hashlib, json, os, sys, urllib.request
API = "https://zenodo.org/api/deposit/depositions"
tok = sys.stdin.readline().strip()
assert tok, "no token on stdin"
H = {"Authorization": f"Bearer {tok}"}

def call(method, url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, method=method, headers={**H, **(headers or {})})
    with urllib.request.urlopen(req, timeout=3600) as r:
        return json.load(r)

cmd, dep = sys.argv[1], sys.argv[2]
d = call("GET", f"{API}/{dep}")
if cmd == "info":
    print("state", d["state"], "submitted", d["submitted"], "title", d["metadata"]["title"])
    for f in d["files"]:
        print(f"  {f['filename']:40s} {f['filesize']:>12d} {f['checksum']}")
elif cmd in ("put", "replace"):
    path, md5 = sys.argv[3], sys.argv[4]
    name = os.path.basename(path)
    assert d["state"] != "done" and not d["submitted"], "deposition already published"
    if cmd == "replace":  # delete the draft's file of the same name only if it is the expected old version
        old_md5 = sys.argv[5]
        old = [f for f in d["files"] if f["filename"] == name]
        assert len(old) == 1 and old[0]["checksum"] == old_md5, f"draft file is not the expected old version: {old}"
        req = urllib.request.Request(f"{API}/{dep}/files/{old[0]['id']}", method="DELETE", headers=H)
        with urllib.request.urlopen(req, timeout=600) as r:
            assert r.status == 204, r.status
        print("deleted old", name, old_md5)
        d = call("GET", f"{API}/{dep}")
    assert name not in {f["filename"] for f in d["files"]}, f"{name} already in the draft"
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    assert h.hexdigest() == md5, f"local md5 {h.hexdigest()} != {md5}"
    with open(path, "rb") as f:
        r = call("PUT", f"{d['links']['bucket']}/{name}", data=f,
                 headers={"Content-Type": "application/octet-stream", "Content-Length": str(os.path.getsize(path))})
    print("uploaded", r["key"], r["size"], r["checksum"])
    assert r["checksum"] == f"md5:{md5}", "MD5 MISMATCH after upload"
    print("MD5 OK")
elif cmd == "desc":
    print(d["metadata"]["description"])
if cmd == "subst":  # zen_upload.py subst DEP_ID SUBST_JSON: each old string must occur exactly once
    md = d["metadata"]
    desc = md["description"]
    for old, new in json.load(open(sys.argv[3])):
        assert desc.count(old) == 1, f"expected exactly one occurrence of: {old[:60]}"
        desc = desc.replace(old, new)
    md["description"] = desc
    r = call("PUT", f"{API}/{dep}", data=json.dumps({"metadata": md}).encode(), headers={"Content-Type": "application/json"})
    print("description updated;", len(r["metadata"]["description"]), "chars")
