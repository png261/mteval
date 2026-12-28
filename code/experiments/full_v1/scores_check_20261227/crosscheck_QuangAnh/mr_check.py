"""MR lists: score files against mr_spec.json and pairs.json of the Zenodo packages. Read-only, nothing is extracted to disk.

    python -I mr_check.py <folder with the 11 tar.gz> <drive folder> <catalog.json> <out csv>
"""
import csv, gzip, hashlib, itertools, json, sys, tarfile
from pathlib import Path

PKG, DRIVE, CATALOG, OUT = map(Path, sys.argv[1:5])
NAMES = {"print_tokens": "printtokens", "print_tokens2": "printtokens2"}
catalog = {s["tarball"]: s for s in json.load(open(CATALOG))["subjects"].values() if "tarball" in s}
out = []
for subject in sorted(p.name for p in (DRIVE / "scores").iterdir()):
    tar = PKG / f"mteval_{NAMES.get(subject, subject)}_v1.tar.gz"
    h = hashlib.sha256()
    with open(tar, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    found = {}
    with tarfile.open(tar) as t:
        for m in t:
            if m.name.split("/")[-1] in ("mr_spec.json", "pairs.json"):
                found[m.name.split("/")[-1]] = json.load(t.extractfile(m))
    spec = {x["id"] for x in found["mr_spec.json"]}
    paired = {x["mr"] for x in found["pairs.json"]}
    files = sorted((DRIVE / "scores" / subject).glob("*.csv.gz"))
    if subject == "z3":
        files += sorted((DRIVE / "z3_scores_96" / "z3").glob("*.csv.gz"))
    bad = []
    for f in files:
        m = int(f.name.split("_m")[1].split(".")[0])
        with gzip.open(f, "rt", newline="") as fh:
            sets = {frozenset(r["mrs"].split("+")) for r in csv.DictReader(fh)}
        # every combination of m MRs of the package, and nothing else
        if sets != {frozenset(c) for c in itertools.combinations(sorted(spec), m)}:
            bad.append(f.name)
    sha = catalog.get(tar.name, {}).get("sha256", "")
    out.append((subject, tar.name, h.hexdigest(), h.hexdigest() == sha, len(spec), "+".join(sorted(spec)), spec == paired,
                len(files), len(bad)))
    if bad:
        print(subject, "mismatch", bad[:5])
with open(OUT, "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(("subject", "package", "sha256", "sha256_equals_catalog", "M_s", "mrs_in_mr_spec", "pairs_json_same_mrs",
                "score_files_checked", "score_files_mismatch"))
    w.writerows(out)
for r in out:
    print(r[0], "sha_ok", r[3], "M", r[4], "pairs_same", r[6], "files", r[7], "bad", r[8], r[5])
