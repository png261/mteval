"""Write the Croissant metadata (docs/release_v1/croissant.json) of an MTEval release from its Zenodo record.

Croissant (MLCommons, JSON-LD on schema.org/Dataset) describes the 11 package archives (URL, size, MD5 from the record)
and, per package, two record sets read from the JSON files inside the archive: the test pairs (pairs.json) and the
mutants (mutants_all.json). Field meanings follow docs/PACKAGE_SCHEMA_v1.md.

    python tools/publish/make_croissant.py                       # record 24424157 -> docs/release_v1/croissant.json
    mlcroissant validate --jsonld docs/release_v1/croissant.json  # check (pip install mlcroissant)

Reads only the public record; needs no token.
"""

import argparse
import json
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
CONTEXT = {
    "@language": "en", "@vocab": "https://schema.org/", "citeAs": "cr:citeAs", "column": "cr:column",
    "conformsTo": "dct:conformsTo", "cr": "http://mlcommons.org/croissant/", "rai": "http://mlcommons.org/croissant/RAI/",
    "data": {"@id": "cr:data", "@type": "@json"}, "dataType": {"@id": "cr:dataType", "@type": "@vocab"},
    "dct": "http://purl.org/dc/terms/", "equivalentProperty": "cr:equivalentProperty", "examples": {"@id": "cr:examples", "@type": "@json"}, "extract": "cr:extract",
    "field": "cr:field", "fileProperty": "cr:fileProperty", "fileObject": "cr:fileObject", "fileSet": "cr:fileSet",
    "format": "cr:format", "includes": "cr:includes", "isLiveDataset": "cr:isLiveDataset", "jsonPath": "cr:jsonPath",
    "key": "cr:key", "md5": "cr:md5", "parentField": "cr:parentField", "path": "cr:path", "recordSet": "cr:recordSet",
    "references": "cr:references", "regex": "cr:regex", "repeated": "cr:repeated", "replace": "cr:replace", "samplingRate": "cr:samplingRate",
    "sc": "https://schema.org/", "separator": "cr:separator", "source": "cr:source", "subField": "cr:subField",
    "transform": "cr:transform",
}
# (field name, JSON path inside one record, data type, description)
PAIR_FIELDS = [
    ("id", "id", "sc:Integer", "pair id, 0..n-1; the row of the pair in every array of the package"),
    ("name", "name", "sc:Text", "id given by the pair generator"),
    ("mr", "mr", "sc:Text", "metamorphic relation (id in mr_spec.json)"),
    ("suite", "suite", "sc:Integer", "original sampled suite 1..10, 0 for the other pairs"),
]
MUTANT_FIELDS = [
    ("mid", "mid", "sc:Integer", "mutant index in this package"),
    ("op", "op", "sc:Text", "Mull mutation operator"),
    ("file", "file", "sc:Text", "mutated source file"),
    ("line", "line", "sc:Integer", "mutated line"),
    ("status", "status", "sc:Text", "run status of the mutant"),
    ("reached", "reached", "sc:Integer", "pairs (valid or not) whose a or b side executes the mutated line"),
]


def record_set(pkg: str, sub: str, what: str, fields, description: str) -> dict:
    rid = f"{sub}/{what}"
    return {
        "@type": "cr:RecordSet", "@id": rid, "name": rid, "description": description,
        "field": [{"@type": "cr:Field", "@id": f"{rid}/{n}", "name": f"{rid}/{n}", "description": d, "dataType": t,
                   "source": {"fileObject": {"@id": f"{sub}/{what}.json"}, "extract": {"jsonPath": f"$[*].{p}"}}}
                  for n, p, t, d in fields],
    }


def build(record: dict, catalog: dict) -> dict:
    md = record["metadata"]
    files = {f["key"]: f for f in record["files"]}
    dist, sets = [], []
    for sid, meta in catalog["subjects"].items():
        tar = meta.get("tarball")
        if meta.get("availability") != "v1-preview" or tar not in files:
            continue
        f = files[tar]
        root = tar[: -len(".tar.gz")]
        dist.append({"@type": "cr:FileObject", "@id": tar, "name": tar,
                     "description": f"MTEval package of {meta.get('name', sid)}",
                     "contentUrl": f"https://zenodo.org/records/{record['id']}/files/{tar}",
                     "contentSize": f"{f['size']} B", "encodingFormat": "application/x-tar",  # gzip-compressed tar; x-tar is the type mlcroissant unpacks
                     "md5": f["checksum"].split(":", 1)[1]})
        for what in ("pairs", "mutants_all"):
            dist.append({"@type": "cr:FileObject", "@id": f"{sid}/{what}.json", "name": f"{sid}/{what}.json",
                         "containedIn": {"@id": tar}, "contentUrl": f"{root}/{what}.json",
                         "encodingFormat": "application/json"})
        sets.append(record_set(tar, sid, "pairs", PAIR_FIELDS, f"{sid}: metamorphic test pairs (pairs.json)"))
        sets.append(record_set(tar, sid, "mutants_all", MUTANT_FIELDS, f"{sid}: Mull mutants and their run summary (mutants_all.json)"))
    creators = [{"@type": "sc:Person", "name": c["name"], "affiliation": c.get("affiliation", "")} for c in md["creators"]]
    return {
        "@context": CONTEXT, "@type": "sc:Dataset", "conformsTo": "http://mlcommons.org/croissant/1.0",
        "name": "MTEval-v1", "description": md["title"] + ". Metamorphic test pairs, per-side coverage, mutant kill "
        "matrices and seeded/real faults of 11 C/C++ programs, for evaluating test adequacy measures of metamorphic testing.",
        "url": f"https://zenodo.org/records/{record['id']}", "sameAs": f"https://doi.org/{record['doi']}",
        "version": "1.0.0", "datePublished": md["publication_date"],
        "license": "https://creativecommons.org/licenses/by/4.0/" if md["license"]["id"] == "cc-by-4.0" else md["license"]["id"],
        "creator": creators,
        "citeAs": f"https://doi.org/{record['doi']}",
        "keywords": ["metamorphic testing", "test adequacy", "mutation testing", "code coverage"],
        "distribution": dist, "recordSet": sets,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--record", default="24424157")
    ap.add_argument("--record-json", type=Path, help="use a saved copy of https://zenodo.org/api/records/<id>")
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "release_v1" / "croissant.json")
    a = ap.parse_args()
    record = json.loads(a.record_json.read_text()) if a.record_json else \
        httpx.get(f"https://zenodo.org/api/records/{a.record}", timeout=60).raise_for_status().json()
    catalog = json.loads((ROOT / "mteval" / "data" / "catalog.json").read_text())
    wanted = {m.get("tarball") for m in catalog["subjects"].values() if m.get("availability") == "v1-preview"}
    missing = sorted(wanted - {f["key"] for f in record["files"]})
    if missing:  # leave the existing output untouched
        raise SystemExit(f"record {record.get('id')} lacks catalog packages {missing}; {a.out} not written")
    doc = build(record, catalog)
    a.out.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {a.out}: {sum(1 for d in doc['distribution'] if 'containedIn' not in d)} archives, {len(doc['recordSet'])} record sets")


if __name__ == "__main__":
    main()
