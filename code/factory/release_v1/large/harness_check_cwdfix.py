#!/usr/bin/env python3
"""End-to-end validation against the ORIGINAL harness: for selected Mull mutants and whole suites, run the artifact's
own `scripts/mull_harness_<subject>.sh` (exactly what mull-runner executes per suite) and compare its verdict
(exit status) with ours (mull_km.harness_fails over the suite's pairs, and the fork-server path).

usage (inside dc_<subject>, artifact Code/mc mounted at ARTIFACT):
  harness_check.py OUT ARTIFACT_MC N_MUTANTS SEED [LINES_JSON]
LINES_JSON (optional): {"<file>:<line>": weight} to prefer mutants on lines known to be fault-revealing.
Writes OUT/harness_check.json: per (mutant, mr, suite): original exit code, our verdicts, agreement.
"""

import json
import os
import random
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, "/home/nguyendinhquy/mc-validity/common/code/mull")
import mull_km as K


def original_verdict(artifact, subject, method, input_dir, suite, mutant):
    """Run the artifact harness for one suite; returns (killed: bool, seconds)."""
    with tempfile.TemporaryDirectory() as wd:
        if subject == "cvc4":  # DIAGNOSTIC COPY (Chi 25/11): artifact harness calls cvc4_mull/build/bin/cvc4 relative to /app
            os.symlink("/app/cvc4_mull", os.path.join(wd, "cvc4_mull"))
        with open(os.path.join(wd, "configure.ini"), "w") as f:
            f.write(
                "[general]\nmark=MCMARKER\n[target]\n"
                f"program={subject}\nmethod={method}\nmutation_binary_path={K.CONF['bin']}\n"
            )
        env = dict(os.environ)
        if subject == "tvm":  # as run_side_tvm: the Mull build of TVM
            env.update(TVM_HOME="/app/tvm_mull", PYTHONPATH="/app/tvm_mull/python")
        if mutant:
            env[mutant] = "1"
        t0 = time.time()
        cp = subprocess.run(
            ["bash", os.path.join(artifact, "scripts", f"mull_harness_{subject}.sh"), input_dir, str(suite)],
            cwd=wd,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=3600,
        )
        return cp.returncode == 1, time.time() - t0


def main():
    out, artifact, n, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    weights = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}
    pairs = K.load_pairs(out)
    by_suite = {}
    for p in pairs:
        by_suite.setdefault((p["mr"], p["suite"]), []).append(p)
    smp = [m for m in json.load(open(os.path.join(out, "sample.json")))["sample"] if m["covered"]]
    rng = random.Random(seed)
    hot = [m for m in smp if f"{m['file']}:{m['line']}" in weights]
    chosen = rng.sample(hot, min(n // 2, len(hot)))
    chosen += rng.sample([m for m in smp if m not in chosen], n - len(chosen))
    if K.FSRV:  # fork-server (SQLite only): the common prefix
        K.prefix_file(out, {p["id"]: p for p in pairs})
    rows = []
    for mr in sorted({p["mr"] for p in pairs}):
        suite = 1
        ps = by_suite[(mr, suite)]
        input_dir = os.path.dirname(os.path.dirname(os.path.dirname(ps[0]["a"])))  # .../sampled_<mr>
        for m in [None, *chosen]:
            mid = m["id"] if m else None
            orig, t_orig = original_verdict(artifact, K.SUBJ, mr, input_dir, suite, mid)
            # the harness stops at the first failing pair; any() short-circuits the same way
            ours = any(K.run_pair(p, mid)["fail"] for p in ps)  # subject-specific side runner (sql/smt/tvm)
            fs = None
            if K.FSRV:
                paths = {}
                for p in ps:
                    paths[f"p{p['id']}a"], paths[f"p{p['id']}b"] = p["a"], p["b"]
                r = K.run_sides_fsrv(paths, mid, os.path.join(out, "tmp", "hcheck"))
                fs = any(K.harness_fails(mr, r[f"p{p['id']}a"], r[f"p{p['id']}b"]) for p in ps)
            row = {
                "mutant": mid,
                "mr": mr,
                "suite": suite,
                "original": orig,
                "ours": ours,
                "fsrv": fs,
                "agree": orig == ours and (fs is None or fs == orig),
                "t_original": round(t_orig, 1),
            }
            rows.append(row)
            K.log(row)
    res = {
        "n": len(rows),
        "agree": sum(r["agree"] for r in rows),
        "killed_original": sum(r["original"] for r in rows),
        "rows": rows,
    }
    json.dump(res, open(os.path.join(out, "harness_check.json"), "w"), indent=1)
    K.log("HARNESS CHECK", res["agree"], "/", res["n"], "agree;", res["killed_original"], "suite kills by the original")


if __name__ == "__main__":
    main()
