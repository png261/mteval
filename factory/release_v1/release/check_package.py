"""Level A test, step 2: a new user checks a downloaded package with code written independently of the packer.
Step A (default): extract the tarball, check MANIFEST.sha256 and the schema invariants, recompute every row of
expected_metrics.json. Step B (--inputs, after `sh fetch_inputs.sh` in the package directory): every input path of
every pair resolves.
usage: python -I verify.py TARBALL WORK_DIR [--inputs]"""
import hashlib
import json
import os
import sys
import tarfile

import numpy as np

tgz, work = sys.argv[1], sys.argv[2]
name = os.path.basename(tgz)[: -len(".tar.gz")]
d = os.path.join(work, name)


def jl(f):
    with open(os.path.join(d, f), encoding="utf-8") as fh:
        return json.load(fh)


def step_a():
    os.makedirs(work, exist_ok=True)
    with tarfile.open(tgz) as t:
        t.extractall(work, filter="data")
    res = {"package": name}
    listed = {}
    with open(os.path.join(d, "MANIFEST.sha256"), encoding="utf-8") as fh:
        for ln in fh.read().splitlines():
            h, p = ln.split("  ", 1)
            listed[p] = h
    present = {os.path.relpath(os.path.join(dp, f), d).replace("\\", "/") for dp, _, fs in os.walk(d) for f in fs}
    present.discard("MANIFEST.sha256")
    bad = [p for p, h in listed.items() if hashlib.sha256(open(os.path.join(d, p), "rb").read()).hexdigest() != h]
    res["manifest"] = (f"{len(listed)} files OK" if not bad and set(listed) == present
                       else f"FAIL bad={bad[:3]} extra={sorted(present - set(listed))[:3]}")
    meta, pairs, clean, recs = jl("subject_meta.json"), jl("pairs.json"), jl("clean.json"), jl("mutants_all.json")
    valid = {int(k) for k, v in clean.items() if v["status"] == "pass"}
    checks = {
        "schema_version": meta.get("schema_version") == "mteval-package/1",
        "readme": os.path.exists(os.path.join(d, "README.md")),
        "ids_0_n": [p["id"] for p in pairs] == list(range(len(pairs))),
        "clean_keys": set(clean) == {str(p["id"]) for p in pairs},
        "input_encoding": all(set(p[s]) == {"argv", "stdin", "file"} for p in pairs for s in "ab"),
        "mr_spec": {m["id"] for m in jl("mr_spec.json")} == {p["mr"] for p in pairs},
        "kills_on_valid": all(set(m["kills"]) | set(m["crashes"]) | set(m["timedout"]) <= valid for m in recs),
        "counts": meta["counts"]["valid_pairs"] == len(valid) and meta["counts"]["mutants_run"] == len(recs),
    }
    res["schema"] = "OK" if all(checks.values()) else "FAIL " + ",".join(k for k, v in checks.items() if not v)
    z = np.load(os.path.join(d, "elements.npz"))
    em = jl("elements_meta.json")
    n = {"line": em["n_line"], "branch": em["n_branch"], "func": em["n_func"]}
    rows = jl("expected_metrics.json")["rows"]
    worst = 0.0
    for r in rows:
        pids = [p["id"] for p in pairs if p["mr"] == r["mr"] and p.get("suite") == r["suite"] and p["id"] in valid]
        u = {k: set() for k in n}
        mc = set()
        for p in pids:
            sides = {s: {k: set(z[f"{p}_{s}_{k}"].tolist()) for k in n} for s in "ab"}
            mc |= sides["a"]["line"] ^ sides["b"]["line"]
            for s in "ab":
                for k in n:
                    u[k] |= sides[s][k]
        ids = set(pids)
        mine = {"valid_pairs": len(pids), "line": len(u["line"]) / n["line"],
                "branch": len(u["branch"]) / max(n["branch"], 1), "func": len(u["func"]) / max(n["func"], 1),
                "mc_line": len(mc) / n["line"], "killed": sum(1 for m in recs if ids & set(m["kills"])),
                "crashed": sum(1 for m in recs if ids & set(m["crashes"]))}
        mine["ms"] = mine["killed"] / len(recs)
        worst = max(worst, max(abs(mine[k] - r[k]) for k in mine))
    res["expected_metrics"] = f"{len(rows)} rows, max diff {worst:.1e}" + (" OK" if worst < 1e-12 else " FAIL")
    if any(k.endswith("_line_count") for k in z.files):  # package >= the add_counts.py version
        bad = 0
        for p in pairs:
            for s in "ab":
                if f"{p['id']}_{s}_line" not in z.files:
                    continue
                li, lc = z[f"{p['id']}_{s}_line"], z[f"{p['id']}_{s}_line_count"]
                bi, bc = z[f"{p['id']}_{s}_branch"], z[f"{p['id']}_{s}_branch_count"]
                hits = z[f"{p['id']}_{s}_hits"]
                ok = (lc.shape == li.shape and bc.shape == bi.shape and (lc > 0).all() and (bc > 0).all()
                      and np.array_equal(np.floor(np.log2(lc.astype(np.float64))).astype(np.int8), hits))
                bad += not ok
        res["counts"] = "OK" if not bad else f"FAIL {bad} sides"
    return res


def step_b():
    pairs = jl("pairs.json")
    prog = name.split("_")[1]
    roots = {"{pkg}": d, "{inputs}": os.path.join(d, "sir", prog, "inputs"), "{files}": os.path.join(d, "files")}
    paths = [x for p in pairs for s in "ab" for x in [p[s]["stdin"], p[s]["file"], *p[s]["argv"]]
             if isinstance(x, str) and x.startswith(("{pkg}/", "{inputs}/", "{files}/"))]  # replace args may start with "{"
    missing = [x for x in paths if not os.path.exists(roots[x.split("/", 1)[0]] + "/" + x.split("/", 1)[1])]
    return {"package": name, "inputs": f"{len(paths)} paths, missing {len(missing)}"
            + (" OK" if not missing else f" FAIL {missing[:2]}")}


print(json.dumps(step_b() if "--inputs" in sys.argv else step_a()))
