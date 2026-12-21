"""Add the raw gcov hit counts to a schema-v1 package (minor version bump, no rerun).

elements.npz gains, for every pair id and side s that already has coverage arrays:
  <id>_<s>_line_count    execution count of each covered line, aligned with <id>_<s>_line
  <id>_<s>_branch_count  execution count of each covered branch outcome, aligned with <id>_<s>_branch
(uint32, or uint64 when a count does not fit). The counts come from the raw coverage the packer read:
  small tier: cov.jsonl written by sir_pipeline.py / sir_tcas_pipeline.py (record id = pair "name");
  large tier: <RAW>/json/<prog>/<mr>/<a|b>/<suite>/<name>.cov.gz written by mc-validity compact_cov.py.
Every side is first re-derived exactly as sir_pack.py / faithful_data.py did and compared with the package's
<id>_<s>_line, <id>_<s>_branch and <id>_<s>_hits arrays; any difference aborts before the package is changed.
Existing members of elements.npz are kept byte for byte: the new arrays are appended to the zip.

usage: add_counts.py PKG_DIR RAW [WORKERS]
  PKG_DIR  unpacked schema-v1 package, changed in place (work on a copy)
  RAW      small tier: path of cov.jsonl; large tier: the directory that holds json/<prog>/
"""
import gzip
import hashlib
import json
import os
import sys
import zipfile
from multiprocessing import Pool

import numpy as np

U32 = np.iinfo(np.uint32).max


def jl(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def jd(o, p):
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(o, f, indent=1)
    os.replace(p + ".tmp", p)


def derive(per_file):
    """Packer logic on one side: per-file count lists -> line/branch indices, hits, counts."""
    lc = np.concatenate([np.asarray(c["l"], dtype=np.int64) for c in per_file]) if per_file else np.zeros(0, np.int64)
    bc = np.concatenate([np.asarray(c["b"], dtype=np.int64) for c in per_file]) if per_file else np.zeros(0, np.int64)
    li, bi = np.nonzero(lc > 0)[0], np.nonzero(bc > 0)[0]
    return {"line": li.astype(np.int32), "branch": bi.astype(np.int32),
            "hits": np.floor(np.log2(lc[li])).astype(np.int8) if len(li) else np.zeros(0, np.int8),
            "line_count": lc[li], "branch_count": bc[bi], "n_line": len(lc), "n_branch": len(bc)}


def narrow(a):
    return a.astype(np.uint32) if (not len(a) or int(a.max()) <= U32) else a.astype(np.uint64)


def load_small(raw, name_to_id):
    """cov.jsonl -> {pid: {side: per_file}}; record sides are a list of files (sir_pipeline) or one dict (tcas)."""
    out = {}
    with open(raw, encoding="utf-8") as f:
        for ln in f:
            r = json.loads(ln)
            pid = name_to_id.get(r["id"])
            if pid is None:
                continue
            out[pid] = {s: (r[s] if isinstance(r[s], list) else [r[s]]) for s in "ab"}
    return out


def large_path(raw, p, side):
    prog = p["a"]["file"].split("/")[2]  # {pkg}/sql/<prog>/sampled_<mr>/a/<suite>/<name>
    return os.path.join(raw, "json", prog, p["mr"], side, str(p["suite"]), p["name"] + ".cov.gz")


def read_gz(path):
    with gzip.open(path, "rt") as f:
        return json.load(f)


def side_job(args):
    pid, side, src = args  # src: per-file list (small) or a .cov.gz path (large)
    if isinstance(src, str):
        if not os.path.exists(src):
            return pid, side, None
        src = read_gz(src)
    return pid, side, derive(src)


def bump_minor(v):
    major, minor, _ = (int(x) for x in v.split("."))
    return f"{major}.{minor + 1}.0"


def write_manifest(d):
    rows = []
    for dp, dn, fns in os.walk(d):
        dn.sort()
        for fn in sorted(fns):
            if fn == "MANIFEST.sha256" and dp == d:
                continue
            p = os.path.join(dp, fn)
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            rows.append(f"{h.hexdigest()}  {os.path.relpath(p, d)}")
    with open(os.path.join(d, "MANIFEST.sha256"), "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")


def main():
    pkg, raw = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    meta = jl(os.path.join(pkg, "subject_meta.json"))
    em = jl(os.path.join(pkg, "elements_meta.json"))
    pairs = jl(os.path.join(pkg, "pairs.json"))
    npz_path = os.path.join(pkg, "elements.npz")
    z = np.load(npz_path)
    keys = set(z.files)
    assert not any(k.endswith(("_line_count", "_branch_count")) for k in keys), "package already has counts"
    large = meta["tier"] == "large"
    have = [(p["id"], s) for p in pairs for s in "ab" if f"{p['id']}_{s}_line" in keys]
    if large:
        by_id = {p["id"]: p for p in pairs}
        jobs = [(pid, s, large_path(raw, by_id[pid], s)) for pid, s in have]
    else:
        sides = load_small(raw, {p["name"]: p["id"] for p in pairs})
        missing = sorted({pid for pid, _ in have} - set(sides))
        assert not missing, f"{len(missing)} packaged pairs have no raw record, e.g. {missing[:3]}"
        jobs = [(pid, s, sides[pid][s]) for pid, s in have]

    tmp = npz_path + ".counts.tmp"
    stats = {"sides": 0, "line_max": 0, "branch_max": 0, "uint64": 0}
    try:
        with Pool(workers) as pool, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as out:
            for pid, s, d in pool.imap(side_job, jobs, chunksize=8):
                assert d is not None, f"pair {pid} side {s}: raw coverage missing"
                empty_raw = d["n_line"] == 0  # a side whose gcovr output was empty (e.g. a coverage-run timeout)
                assert empty_raw or (d["n_line"] == em["n_line"] and d["n_branch"] == em["n_branch"]), \
                    f"pair {pid} {s}: raw has {d['n_line']} lines / {d['n_branch']} branches, package {em['n_line']} / {em['n_branch']}"
                for k in ("line", "branch", "hits"):
                    stored = z[f"{pid}_{s}_{k}"]
                    assert np.array_equal(stored, d[k]), f"pair {pid} {s}: {k} differs from the package"
                for k in ("line_count", "branch_count"):
                    a = narrow(d[k])
                    stats["uint64"] += a.dtype == np.uint64
                    stats[k.split("_")[0] + "_max"] = max(stats[k.split("_")[0] + "_max"], int(a.max()) if len(a) else 0)
                    with out.open(f"{pid}_{s}_{k}.npy", "w", force_zip64=True) as f:
                        np.lib.format.write_array(f, a, allow_pickle=False)
                stats["sides"] += 1
                if stats["sides"] % 2000 == 0:
                    print("verified", stats["sides"], "/", len(jobs), flush=True)
        z.close()
        # all sides verified: append the new members to the original archive (old members untouched)
        with zipfile.ZipFile(tmp) as src, zipfile.ZipFile(npz_path, "a", zipfile.ZIP_DEFLATED, allowZip64=True) as dst:
            for info in src.infolist():
                with src.open(info) as fi, dst.open(info.filename, "w", force_zip64=True) as fo:
                    for chunk in iter(lambda: fi.read(1 << 20), b""):
                        fo.write(chunk)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)

    old_v = meta["package_version"]
    meta["package_version"] = bump_minor(old_v)
    meta["coverage_counts"] = {
        "added_in": meta["package_version"],
        "arrays": {"<id>_<a|b>_line_count": "gcov execution count of each line in <id>_<a|b>_line (same order)",
                   "<id>_<a|b>_branch_count": "gcov count of each branch outcome in <id>_<a|b>_branch (same order)"},
        "source": "raw gcovr counts of the coverage run (no rerun); indices and hits re-derived and checked equal",
        "sides": stats["sides"], "max_line_count": stats["line_max"], "max_branch_count": stats["branch_max"],
    }
    jd(meta, os.path.join(pkg, "subject_meta.json"))
    em["count_arrays"] = ["line_count", "branch_count"]
    jd(em, os.path.join(pkg, "elements_meta.json"))

    rd = os.path.join(pkg, "README.md")
    with open(rd, encoding="utf-8") as f:
        txt = f.read()
    old_row = "| `elements.npz` | `<id>_<a|b>_line`, `_hits` (floor(log2 count)), `_branch`, `_func`: covered element indices |"
    assert old_row in txt and f"(package {old_v}," in txt, "README layout changed; update add_counts.py"
    txt = txt.replace(old_row, old_row + "\n| | `_line_count`, `_branch_count`: execution count of each covered line / branch "
                      "outcome, aligned with `_line` / `_branch` (added in " + meta["package_version"] + ") |")
    txt = txt.replace(f"(package {old_v},", f"(package {meta['package_version']},")
    with open(rd, "w", encoding="utf-8") as f:
        f.write(txt)
    write_manifest(pkg)
    print(json.dumps({"package": os.path.basename(pkg.rstrip("/")), "version": f"{old_v} -> {meta['package_version']}",
                      **stats}))


if __name__ == "__main__":
    main()
