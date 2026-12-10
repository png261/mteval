#!/usr/bin/env python3
"""
Download the subjects used by the TV2 evaluation straight from the Zenodo record, verifying each tarball against the
md5 that Zenodo publishes for it (the md5s and some tarball names in mteval/data/catalog.json are out of date while
nhóm 1 re-uploads the packages, so `mteval dataset download` fails). Needs ZENODO_TOKEN (the record is a draft).

Run from code/:
    ZENODO_TOKEN=... python experiments/fetch_tv2_subjects.py [--subjects tcas ...] [--force]
Writes experiments/outputs/fetch_tv2_subjects.json with the md5 of every package used.
"""
import argparse
import json
from pathlib import Path

from mteval.data_loader import zenodo as z

# subject id used by MTEval -> tarball name on Zenodo record 24424157
TARBALLS = {s: f"mteval_{s.replace('_', '')}_v1.tar.gz" for s in
            ["tcas", "totinfo", "replace", "schedule", "schedule2", "print_tokens", "print_tokens2", "sqlite", "duckdb", "grep", "z3"]}


class ZenodoOnlyChecksum(z.ZenodoClient):
    """Same download and unpack code as the CLI, but the md5 is checked against the Zenodo record only."""

    def _verify_checksum(self, path, file_info, meta):
        expected = z._md5_values(file_info, None)
        actual = z.compute_md5(path)
        if not expected or actual not in expected:
            raise z.ZenodoDownloadError(f"{path.name}: md5 {actual} not in Zenodo's {sorted(expected)}")
        self.verified[path.name] = actual


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subjects", nargs="+", default=list(TARBALLS))
    ap.add_argument("--record", default=z.DEFAULT_ZENODO_RECORD)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    client = ZenodoOnlyChecksum()
    client.verified = {}
    original = z.Catalog.load

    def catalog_with_zenodo_names(*a, **k):
        cat = original(*a, **k)
        for sid, tb in TARBALLS.items():
            cat.subjects.setdefault(sid, {})["tarball"] = tb
        return cat

    z.Catalog.load = catalog_with_zenodo_names
    record_files = {(f.get("filename") or f.get("key")): f.get("checksum") for f in client.get_record_files(args.record)}
    done = {}
    for sid in args.subjects:
        tb = TARBALLS[sid]
        if tb not in record_files:
            print(f"[!] {sid}: {tb} is not on record {args.record}")
            continue
        path = client.download_subject(sid, record_id=args.record, force=args.force)
        done[sid] = {"tarball": tb, "zenodo_checksum": record_files[tb], "path": str(path)}
        print(f"[+] {sid}: {path}")
    out = Path("experiments/outputs")
    out.mkdir(parents=True, exist_ok=True)
    target = out / "fetch_tv2_subjects.json"
    old = json.loads(target.read_text())["subjects"] if target.exists() else {}  # keep the md5 of subjects fetched earlier
    target.write_text(json.dumps({"record": args.record, "subjects": {**old, **done}}, indent=2))


if __name__ == "__main__":
    main()
