"""Compare two MTEval subject packages file by file and by content (reference vs rebuilt).

Byte-level: every file of both packages (SHA-256). Content-level, for the files that differ in bytes:
pairs.json, clean.json, mutants_all.json + mutants/, faults/, expected_metrics.json, subject_meta.json, the other
JSON files, and elements.npz array by array (np.savez_compressed stores the write time in the zip, so the bytes of
two identical npz files differ). Mutant ids contain the absolute path of the compiled file inside the container;
they are compared both as written and with the path removed.

usage: python compare_packages.py REF_DIR NEW_DIR [OUT_JSON]   (prints a summary, writes the full report as JSON)
"""
import hashlib
import json
import os
import re
import sys

import numpy as np


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def files(d):
    return {os.path.relpath(os.path.join(dp, f), d).replace("\\", "/") for dp, _, fs in os.walk(d) for f in fs}


def jl(d, f):
    with open(os.path.join(d, f), encoding="utf-8") as fh:
        return json.load(fh)


def json_paths_diff(a, b, path="", out=None, limit=50):
    """Paths where two JSON values differ (dict keys, list indices)."""
    out = [] if out is None else out
    if len(out) >= limit:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append({"path": f"{path}/{k}", "ref": a.get(k, "<missing>"), "new": b.get(k, "<missing>")})
            else:
                json_paths_diff(a[k], b[k], f"{path}/{k}", out, limit)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            json_paths_diff(x, y, f"{path}[{i}]", out, limit)
    elif a != b:
        out.append({"path": path or "/", "ref": a, "new": b})
    return out


STRIP = re.compile(r":/[^:]*/")  # mutant id "op:/abs/path/file.c:l:c:l:c" -> "op:file.c:l:c:l:c"


def strip_id(mid):
    return STRIP.sub(":", mid, count=1) if isinstance(mid, str) else mid


def by_key(recs, key):
    return {r[key]: r for r in recs}


def cmp_records(ref, new, key, ignore=()):
    """Per-record field differences of two lists of dicts keyed by `key`."""
    R, N = by_key(ref, key), by_key(new, key)
    res = {"n_ref": len(R), "n_new": len(N), "only_ref": sorted(set(R) - set(N))[:10], "only_new": sorted(set(N) - set(R))[:10]}
    fields = {}
    for k in set(R) & set(N):
        for f in set(R[k]) | set(N[k]):
            if f in ignore:
                continue
            if R[k].get(f, "<missing>") != N[k].get(f, "<missing>"):
                fields.setdefault(f, []).append(k)
    res["differing_fields"] = {f: {"n": len(v), "examples": sorted(v, key=str)[:5]} for f, v in sorted(fields.items())}
    res["equal"] = not res["only_ref"] and not res["only_new"] and not fields
    return res


def main():
    ref, new = sys.argv[1], sys.argv[2]
    out_json = sys.argv[3] if len(sys.argv) > 3 else None
    rep = {"ref": os.path.abspath(ref), "new": os.path.abspath(new)}
    fr, fn = files(ref), files(new)
    common = sorted(fr & fn)
    byte_diff = [f for f in common if sha(os.path.join(ref, f)) != sha(os.path.join(new, f))]
    rep["files"] = {"ref": len(fr), "new": len(fn), "common": len(common), "only_ref": sorted(fr - fn),
                    "only_new": sorted(fn - fr), "byte_identical": len(common) - len(byte_diff), "byte_different": byte_diff}
    content = {}
    # pairs, clean
    if "pairs.json" in byte_diff:
        content["pairs.json"] = cmp_records(jl(ref, "pairs.json"), jl(new, "pairs.json"), "id")
    if "clean.json" in byte_diff:
        a, b = jl(ref, "clean.json"), jl(new, "clean.json")
        content["clean.json"] = cmp_records([{"k": k, **v} for k, v in a.items()], [{"k": k, **v} for k, v in b.items()], "k")
    # mutants: summary list and one file per mutant
    if "mutants_all.json" in byte_diff or any(f.startswith("mutants/") for f in byte_diff):
        a, b = jl(ref, "mutants_all.json"), jl(new, "mutants_all.json")
        content["mutants_all.json"] = cmp_records(a, b, "mid")
        content["mutants_all.json (id without path)"] = cmp_records(
            [{**m, "id": strip_id(m.get("id"))} for m in a], [{**m, "id": strip_id(m.get("id"))} for m in b], "mid")
        per = [f for f in byte_diff if f.startswith("mutants/")]
        content["mutants/*.json"] = {"byte_different": len(per), "content_different": [
            f for f in per if json_paths_diff(jl(ref, f), jl(new, f))][:10]}
    # faults
    fl = [f for f in byte_diff if f.startswith("faults/")]
    if fl:
        content["faults/"] = {f: json_paths_diff(jl(ref, f), jl(new, f), limit=5) for f in fl}
    # expected metrics: numbers per row
    if "expected_metrics.json" in byte_diff:
        a, b = jl(ref, "expected_metrics.json"), jl(new, "expected_metrics.json")
        ra = {(r["mr"], r["suite"]): r for r in a["rows"]}
        rb = {(r["mr"], r["suite"]): r for r in b["rows"]}
        worst = 0.0
        for k in set(ra) & set(rb):
            for f in ra[k]:
                if isinstance(ra[k][f], (int, float)) and isinstance(rb[k].get(f), (int, float)):
                    worst = max(worst, abs(ra[k][f] - rb[k][f]))
        content["expected_metrics.json"] = {"rows_ref": len(ra), "rows_new": len(rb), "max_abs_diff": worst,
                                            "other_diffs": json_paths_diff({k: v for k, v in a.items() if k != "rows"},
                                                                           {k: v for k, v in b.items() if k != "rows"})}
    # other JSON files: path-level differences
    done = {"pairs.json", "clean.json", "mutants_all.json", "expected_metrics.json"}
    for f in byte_diff:
        if f.endswith(".json") and f not in done and not f.startswith(("mutants/", "faults/")):
            content[f] = json_paths_diff(jl(ref, f), jl(new, f))
    # elements.npz: arrays
    if "elements.npz" in common:
        za, zb = np.load(os.path.join(ref, "elements.npz")), np.load(os.path.join(new, "elements.npz"))
        ka, kb = set(za.files), set(zb.files)
        diff_keys = [k for k in sorted(ka & kb) if za[k].dtype != zb[k].dtype or not np.array_equal(za[k], zb[k])]
        content["elements.npz"] = {"keys_ref": len(ka), "keys_new": len(kb), "only_ref": sorted(ka - kb)[:5],
                                   "only_new": sorted(kb - ka)[:5], "arrays_different": len(diff_keys),
                                   "examples": diff_keys[:5], "bytes_identical": "elements.npz" not in byte_diff}
    # text files
    for f in byte_diff:
        if f.endswith((".md", ".sh", ".sha256", ".txt")):
            with open(os.path.join(ref, f), encoding="utf-8") as x, open(os.path.join(new, f), encoding="utf-8") as y:
                la, lb = x.read().splitlines(), y.read().splitlines()
            content[f] = {"lines_ref": len(la), "lines_new": len(lb),
                          "differing_lines": [{"line": i + 1, "ref": p, "new": q} for i, (p, q) in enumerate(zip(la, lb)) if p != q][:8]}
    rep["content"] = content
    # verdict: same data when every content comparison is equal (npz bytes may differ by the zip time stamp)
    same = (not rep["files"]["only_ref"] and not rep["files"]["only_new"]
            and all(v.get("equal", True) for k, v in content.items() if isinstance(v, dict) and "equal" in v)
            and content.get("elements.npz", {}).get("arrays_different", 0) == 0
            and content.get("expected_metrics.json", {}).get("max_abs_diff", 0) == 0)
    rep["verdict"] = "same data" if same else "differences found (see content)"
    if out_json:
        with open(out_json, "w", encoding="utf-8") as fh:
            json.dump(rep, fh, indent=1, ensure_ascii=False, default=str)
    print(json.dumps({"verdict": rep["verdict"], "files": {k: (v if isinstance(v, int) else v[:12]) for k, v in rep["files"].items()},
                      "content_keys_with_differences": sorted(content)}, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
