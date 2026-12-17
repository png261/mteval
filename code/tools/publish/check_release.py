#!/usr/bin/env python3
"""Pre-release gate (DATASET_TODO_v2 item 21): every check we run by hand before a Zenodo upload, in one command.
Exits 1 if any check fails; zen_upload.py must not be run then.

usage: python tools/publish/check_release.py WORK_DIR PACKAGE.tar.gz ...

Per tarball: factory/release_v1/release/check_package.py (MANIFEST.sha256, schema invariants, every row of
expected_metrics.json, count arrays), then mteval's schema-v1 validator on the extracted package.
Over all tarballs: tools/publish/sync_catalog.py --check (catalog counts, size, md5, sha256 equal the tarballs).
"""
import json
import subprocess
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CODE))
from mteval.dataset.schema_v1 import check_schema_v1  # noqa: E402


def main(work, tarballs):
    failed = []
    for t in tarballs:
        out = subprocess.run([sys.executable, str(CODE / "factory/release_v1/release/check_package.py"), t, work],
                             capture_output=True, text=True)
        res = json.loads(out.stdout) if out.returncode == 0 and out.stdout.strip() else {"check_package": out.stderr[-500:]}
        errors = [f"{k}: {v}" for k, v in res.items() if k != "package" and "OK" not in str(v)]
        errors += check_schema_v1(Path(work) / Path(t).name[: -len(".tar.gz")])
        print(("FAIL " if errors else "ok   ") + Path(t).name, *errors, sep="\n  ")
        failed += [t] if errors else []
    cat = subprocess.run([sys.executable, str(CODE / "tools/publish/sync_catalog.py"), "--check", *tarballs])
    if cat.returncode:
        failed.append("catalog.json")
    print("RELEASE BLOCKED:" if failed else "all checks passed", *failed)
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2:]))
