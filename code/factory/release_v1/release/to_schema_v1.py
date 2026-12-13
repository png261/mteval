#!/usr/bin/env python3
"""Convert an MTEval v1 preview package (output of pack_release.py) to package schema v1 (docs/PACKAGE_SCHEMA_v1.md).

Reads SRC (never writes it) and writes OUT, a new directory. Data files are copied unchanged, except:
  pairs.json        one input encoding for every subject: {"argv": [...], "stdin": path|null, "file": path|null},
                    paths rooted at {pkg} (shipped), {inputs} or {files} (downloaded by fetch_inputs.sh)
  subject_meta.json the old fields kept, the structured fields of the schema added
  mutants           field "equivalent": null added (no equivalent-mutant filter has run)
and adds mr_spec.json, population.json, expected_metrics.json, README.md and a new MANIFEST.sha256.
outputs.jsonl (optional in the schema) is not produced.

usage: to_schema_v1.py SRC OUT        (then: to_schema_v1.py --check OUT)"""
import collections
import glob
import hashlib
import json
import os
import re
import shutil
import sys

import numpy as np

SCHEMA = "mteval-package/1"
IMG = {"sqlite": "sha256:113fd8ddc673abf59ec34b93f63c9cb8fe48612aae598f9b60b0c777f2e29175",
       "duckdb": "sha256:fd9dd35e8656f477bfb8d6a7745f4662fcd5f36fc534414bd42f1cc4b15803c0",
       "z3": "sha256:1750525f96343c57547225b8fbf53d1a89671cb20ba23eb2ae4f5a17820ccb19",
       "cvc4": "sha256:a40034c4f76981958868318f5b70a9aa4876c328d0f6554c485d6da45fbfbf99",
       "tvm": "sha256:8b3d3d3da3f5cd1d05f7398e3abb97d06ebcd446531f12a4e48ec4e05751720f"}
SIR_IMG = IMG["sqlite"]  # every SIR run used dc_sqlite
BA = "Ba et al., ISSTA 2026, artifact github.com/nus-test/metamorphic_coverage @5d52863"
TLP = "Rigger and Su, OOPSLA 2020 (TLP)"
XIE = "Xie, Wong, Chen, Xu, IST 55(5) 2013, Sec. 4.1"
DBMS_MRS = {
    "where": (TLP, "WHERE partitioning: Q equals the union of Q WHERE p, Q WHERE NOT p, Q WHERE p IS NULL", "tlp_union"),
    "groupby": (TLP, "GROUP BY partitioning of Q, compared as sets", "tlp_groupby"),
    "having": (TLP, "HAVING partitioning of an aggregate query", "tlp_union"),
    "distinct": (TLP, "DISTINCT partitioning, compared as sets", "tlp_distinct"),
    "aggregate": (TLP, "aggregate partitioning: the aggregate of Q equals the combination of the partial aggregates",
                  "tlp_aggregate"),
    "norec": ("Rigger and Su, ESEC/FSE 2020 (NoREC)",
              "SELECT COUNT(*) ... WHERE p equals SUM((p) IS TRUE) over the unoptimized query", "norec_count"),
}
SMT_MRS = {
    "fusion_sat": ("Winterer, Zhang, Su, PLDI 2020 (YinYang)",
                   "semantic fusion of two satisfiable seeds; side a runs the seeds, side b the fused formula",
                   "sat_consistent"),
    "fusion_unsat": ("Winterer, Zhang, Su, PLDI 2020 (YinYang)",
                     "semantic fusion of two unsatisfiable seeds; side a runs the seeds, side b the fused formula",
                     "sat_consistent"),
    "sae": ("smtfuzz e270740 mutation.py (SAE)", "side b adds random check-sat-assuming cubes to side a; most pairs "
            "violate the relation on the original solver, so SAE pairs are for coverage and MC only", "sat_consistent"),
}
HIRGEN = "Ma et al., ISSTA 2023 (HirGen 322f22f)"
TVM_MRS = {  # artifact scripts/mull_harness_tvm.sh: python3 a; python3 b; the exit statuses must be equal
    "mutation": (HIRGEN, "side b builds and runs a mutated, semantically equivalent version of the Relay graph of side a",
                 "exit_status_equal"),
    "optimization": (HIRGEN, "side b applies a sequence of Relay optimization passes to the graph of side a before "
                     "building; Ba et al. report its mutation score as N/A (high false alarms), so optimization pairs "
                     "are for coverage and MC only", "exit_status_equal"),
}
SIR_MRS = {
    "tcas": ["modify Own_Tracked_Alt and Other_Tracked_Alt keeping the advisory conditions",
             "modify Up_Separation and Down_Separation keeping the advisory conditions",
             "modify Alt_Layer_Value keeping the advisory conditions"],
    "totinfo": ["duplicate the whole input file", "duplicate one table", "scale every value of one table by k"],
    "replace": ["extend or permute a bracketed sub-expression", "bracket simple characters",
                "replace an escape character by its bracketed form"],
    "schedule": ["QUANTUM_EXPIRE (5) replaced by BLOCK (3) + UNBLOCK (4 r)",
                 "NEW_JOB with priority i+1 replaced by NEW_JOB i + UPGRADE_PRIO (2 i r)",
                 "in a segment of commands 1..5, drop every 3/4 and add k = m - n BLOCKs or -k UNBLOCKs"],
    "printtokens": ["change lower case into upper case", "delete comments", "insert comments"],
    "grep": None,  # from grep_gen.py: below
}
SIR_MRS["schedule2"] = SIR_MRS["schedule"]
SIR_MRS["printtokens2"] = SIR_MRS["printtokens"]
GREP_MRS = {
    "xie_mr1": (XIE + ".1", "completely decompose a bracket: [a-c] -> (a|b|c)"),
    "xie_mr2": (XIE + ".1", "split a bracket into two: [abcdef] -> ([ab]|[c-f])"),
    "xie_mr3": (XIE + ".1", "bracket simple characters: abc -> [a][b][c]"),
    "cao_mr1": ("Cao, Zhou, Chen, QSIC 2013, grep MR1", "range -> enumeration: [0-9] -> [0123456789]"),
    "cao_mr3": ("Cao, Zhou, Chen, QSIC 2013, grep MR3", "range <-> predefined class: [0-9] -> [[:digit:]]"),
    "cao_mr6": ("Cao, Zhou, Chen, QSIC 2013, grep MR6", "predefined class -> enumeration: [[:digit:]] -> [0123456789]"),
}
SIR_RUNTIME = {"side_timeout_s": 2, "max_timeouts_per_mutant": 50, "container_memory": "2g", "cores_per_run": 1,
               "stdout_cap": "none (16 MB for runs started after 27/11/2026 06:15, see deviations)",
               "pair_generation_seed": 20261124, "suite_split": "seeded shuffle 'suite:<subject>:<mr>'",
               "server_cpu": "see README of the repo (code/factory/release_v1)"}
LARGE_RUNTIME_SMT = {"solver_timeout_s": 5, "mutant_sample_seed": 2026, "mutant_sample_size": 2000,
                     "suite_split": "artifact sampling_testcase.py (10 x 100)"}
LARGE_RUNTIME_DBMS = {"side_timeout_s": 600, "mutant_sample_seed": 2026, "mutant_sample_size": 2000,
                      "suite_split": "artifact sampling_testcase.py (10 x 100)",
                      "pool": "SQLancer e3fbde0d, one generated database, 100,000 queries, no fixed seed"}
SUBJ = {
    "sqlite": dict(name="SQLite", version="0450236c6cb12447678f1f0442934aceae0d7421",
                   url="https://github.com/sqlite/sqlite/tree/0450236c6cb12447678f1f0442934aceae0d7421",
                   license="blessing (public domain)", runtime=LARGE_RUNTIME_DBMS),
    "duckdb": dict(name="DuckDB", version="v0.5.1", url="https://github.com/duckdb/duckdb/releases/tag/v0.5.1",
                   license="MIT", runtime={**LARGE_RUNTIME_DBMS, "cores_per_run": 6}),
    "z3": dict(name="Z3", version="3049f57", url="https://github.com/Z3Prover/z3/tree/3049f57", license="MIT",
               runtime=LARGE_RUNTIME_SMT),
    "cvc4": dict(name="CVC4", version="40eac7f", url="https://github.com/CVC4/CVC4-archived/tree/40eac7f",
                 license="BSD-3-Clause (CVC4 modified BSD)", runtime=LARGE_RUNTIME_SMT),
    "tvm": dict(name="TVM", version="124813f", url="https://github.com/apache/tvm/tree/124813f", license="Apache-2.0",
                runtime={"side_timeout_s": 600, "mutant_sample_seed": 2026, "mutant_sample_size": 2000,
                         "suite_split": "artifact sampling_testcase.py (10 x 100)",
                         "pool": "HirGen 322f22f with the artifact patch"}),
    "tcas": dict(name="tcas", version="SIR 2.0"), "totinfo": dict(name="tot_info", version="SIR 2.0"),
    "replace": dict(name="replace", version="SIR 2.1"), "schedule": dict(name="schedule", version="SIR 2.0"),
    "schedule2": dict(name="schedule2", version="SIR 2.0"), "printtokens": dict(name="print_tokens", version="SIR 2.0"),
    "printtokens2": dict(name="print_tokens2", version="SIR 2.0"),
    "grep": dict(name="grep", version="SIR grep v5 (GNU grep 2.4.2)",
                 url="https://github.com/psuplus/CtChecker/tree/b4bcaea/ResearchTests/SIR/grep",
                 license="GPL-2.0-or-later (not redistributed)"),
}
for s in ("tcas", "totinfo", "replace", "schedule", "schedule2", "printtokens", "printtokens2"):
    SUBJ[s].update(url="https://github.com/xuexuehan/Siemens-suite/tree/4c5c26a",
                   license="SIR terms of use (not redistributed)")
DEVIATIONS = {
    "tcas": ["runtime.pair_generation_seed is 20261123, the default of gen_tcas_xie.py that reproduces these pairs; "
             "packages built before 13/12/2026 (v1.0) record 20261124, the seed of the other SIR programs"],
    "sqlite": ["kills were run with a fork-server; every stored kill was re-run on 28/11/2026 with the plain Mull binary and "
               "the artifact harness, and the 2,869 of 43,739 kill cells it does not reproduce are removed (listed per mutant "
               "in kills_not_reproduced). Most are mutants that hang the plain binary (k754 shell.c:690 drops all 2,391 "
               "kills; k1886 drops 124); k754 and k1830 lose all kills, so 118 of the 120 killed mutants remain killed. "
               "Re-run side timeout: 60 s for 74 mutants, 10 s for the other 45 (k754 not re-run)",
               "MC of MR distinct is below Table 4 of Ba et al. (mean of 10 suites 1.05 % against 2.14 %). The pool is one "
               "random SQLancer database without a fixed seed, as in the artifact; three pools from new seeds (28/11/2026, "
               "same generator, all 10 suites) gave 1.90 %, 1.59 % and 1.25 % (single suites up to 2.25 %), so the pool "
               "alone moves MC by this much and this package's pool is at the low end. Ba et al. do not publish their pool"],
    "schedule": ["MR1 and MR2 use ratio 0.999 where Xie et al. give 1.00 (1.00 points past the end of the queue in SIR "
                 "schedule, so the follow-up command did nothing)"],
    "grep": ["stdout of each run is capped at 16 MB (over the cap = crash) for the mutants run after 27/11/2026 06:15; "
             "the first 1,564 mutants ran with stdout read into memory, which differs only for sides writing more "
             "than 16 MB", "pairs use grep v5 (2.4.2), not the grep 1.2 of Xie et al."],
    "printtokens2": ["pairs where the program overwrote the gcov counters of a side (xie_mr3 follow-ups with long "
                     "comment lines; gcovr stops on a negative count, or a count is above 10^9) are marked "
                     "cov_corrupt and are not valid"],
    "z3": ["pairs whose gcov run hit the 5 s timeout have an empty coverage side and are marked cov_empty",
           "line coverage, MC and mutation score differ from Table 4 of Ba et al.; their Z3 test pool is not published"],
    "cvc4": ["the mutant population includes libcvc4.so (21,181 mutants, mull-runner --ld-search-path); the artifact of "
             "Ba et al. mutates only the cvc4 driver (125 mutants), so the mutation score is not comparable with their Table 4",
             "MC differs from Table 4 of Ba et al.; their CVC4 test pool is not published"],
    "duckdb": ["the test pool was regenerated (one random SQLancer database, no fixed seed); line coverage is "
               "above Table 4 of Ba et al. for every suite. Two pools from new seeds (27/11/2026) gave 27.2 % and 24.3 % "
               "line for suite 1 against 20.0-21.8 % in Ba et al., so the seed does not explain the gap. The pool is "
               "generated with the artifact's SQLancer commit, patch and options, coverage counts src/ only as in the "
               "artifact's gcovr.cfg, and an independent rebuild on another machine gives the same suite-1 line coverage "
               "for all 6 MRs; the remaining difference is the test pool, which Ba et al. do not publish",
               "mutants ran with 6 CPU cores visible to DuckDB, and some kills depend on it: re-running 200 stored cells "
               "(seed 2026) on 6 cores agreed on 196, on 1 core on 183 (k1582, expression_binder.cpp:184, kills only "
               "with 6 cores). Re-runs need the same core count (runtime.cores_per_run)"],
    "tvm": ["the baseline of kit tvm/v1 ran with HOME=/, so 'import tvm' failed at once and every pair passed; this "
            "package uses the baseline re-run with HOME=/tmp (kit tvm/v2): 396 of the 1,000 optimization pairs fail on the "
            "original and are invalid. Mutants always ran with HOME=/tmp",
            "line coverage and MC are above Table 4 of Ba et al. (mutation: line 19.0 % against 15.3 %, MC 14.7 % against "
            "3.27 %; optimization: line 20.9 % against 17.5 %, MC 12.9 % against 5.08 %). Not run-to-run noise: re-running "
            "10 pairs (28/11/2026) changes 0-1,149 lines per side, against 1,872-9,891 lines in a XOR b. For mutation the "
            "cause is HirGen: 301 of 1,000 pairs are ill-formed (side b stops at once with 'Cannot find global var', side a "
            "runs on, both exit non-zero, so the exit-code oracle passes); without them suite MC is 4.70 %. For optimization "
            "498 of the 604 valid pairs have both sides exit non-zero; its gap is not explained further. The pool is "
            "regenerated and Ba et al. do not publish theirs. Classes per pair: clean.json program_class, "
            "subject_meta.program_classes",
            "5 of the 402 sampled mutants on covered lines (k399, k574, k611, k1489, k1706) were stopped unfinished after "
            "about 10 h and are not included",
            "the oracle compares exit codes, so a side killed for running out of the 8 GB container memory (exit 137) next "
            "to a normal side counts as a kill; crash signals are not stored, so such kills cannot be told apart"],
    "printtokens": ["xie_mr1 (upper-case the input) is implemented as Xie et al. state it; it does not hold for "
                    "keywords without letters such as '=>', so 258 of the 259 invalid xie_mr1 pairs fail on the original "
                    "program for this reason and are excluded from the valid pairs"],
    "printtokens2": ["xie_mr1 (upper-case the input) is implemented as Xie et al. state it; it does not hold for "
                     "keywords without letters such as '=>', so all 227 invalid xie_mr1 pairs fail on the original "
                     "program for this reason and are excluded from the valid pairs"],
}
# Re-run of a seeded sample of stored cells (28/11/2026, kill_stability.py / stab_large.py): same binary, harness, timeout.
# Results are kept in the repo next to this script (copied 29/11 from ~/chi/mteval_release/stability_2711; scripts:
# sir/kill_stability.py, large/stab_large.py; duckdb_1core/ is the 1-core control run). STAB_DIR overrides the location.
STAB = os.environ.get("STAB_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "stability_2711"))
STAB_NOTE = {
    "sqlite": "re-run with the plain Mull binary (the stored kills used a fork-server), before kill_verification; the 5 "
              "disagreeing cells (k754 x4, k1003 pair 5679) are no longer in kills",
    "duckdb": "6 cores, as the original run; k181 and k1292 also differ between the 3 repeats; the stored kill of k1019 "
              "has both sides ending with signal 11",
}


def kill_stability(name):
    fs = sorted(glob.glob(f"{STAB}/{name}_large_*.json") or glob.glob(f"{STAB}/{name}.json"))
    if not fs:
        return None
    out, miss = collections.Counter(), []
    for f in fs:
        d = jl(f)
        out.update(d["rerun"])
        miss += [{"mutant": x["k"], "pair": x["pair"], "stored": x["stored"], "rerun_3x": x["rerun3x"]} for x in d.get("miss", [])]
    r = {"what": "a seeded sample (seed 2026) of stored cells, half killed and half survived, re-run with the same "
                 "binary, harness and timeout; outcomes are stored -> re-run",
         "cells": sum(out.values()), "agree": sum(v for k, v in out.items() if k.split("->")[0] == k.split("->")[1]),
         "outcomes": dict(sorted(out.items()))}
    if miss:
        r["disagreeing_cells"] = miss
    elif r["cells"] > r["agree"]:
        r["disagreeing_cells"] = "not recorded per cell (SIR re-run script keeps counts only)"
    if name in STAB_NOTE:
        r["note"] = STAB_NOTE[name]
    return r
LIMITATIONS = ["no equivalent-mutant filter has run (mutant field `equivalent` is null)",
               "no program outputs are included (outputs.jsonl is optional in the schema); checking validity or kills "
               "again needs a rerun"]


def jl(p):
    with open(p) as f:
        return json.load(f)


def jd(o, p, indent=None):
    with open(p, "w") as f:
        json.dump(o, f, indent=indent)


def side_input(x, large):
    """One encoding: {"argv", "stdin", "file"}."""
    if large:  # "sql/..." path of the SQL / SMT / TVM file the harness runs
        return {"argv": [], "stdin": None, "file": "{pkg}/" + x}
    if isinstance(x, list):  # tcas: arguments only
        return {"argv": [str(v) for v in x], "stdin": None, "file": None}
    st = x.get("stdin")
    if st:
        kind, rel = st.split(":", 1)
        st = ("{inputs}/" if kind == "inputs" else "{pkg}/fu/") + rel
    argv = [a.replace("@F/", "{files}/") for a in x["args"]]
    return {"argv": argv, "stdin": st, "file": None}


def suite_metrics(pids, z, n):
    cov = {k: set() for k in ("line", "branch", "func")}
    mc = set()
    for p in pids:
        a, b = (set(z[f"{p}_{s}_line"].tolist()) for s in "ab")
        mc |= a ^ b
        for k in cov:
            for s in "ab":
                cov[k].update(z[f"{p}_{s}_{k}"].tolist())
    return {"line": len(cov["line"]) / n["line"], "branch": len(cov["branch"]) / max(n["branch"], 1),
            "func": len(cov["func"]) / max(n["func"], 1), "mc_line": len(mc) / n["line"]}


def convert(src, out):
    name = re.sub(r"^mteval_|_v1$", "", os.path.basename(src.rstrip("/")))
    assert name in SUBJ, name
    assert not os.path.exists(out), f"{out} exists"
    large = name in IMG
    shutil.copytree(src, out)
    os.remove(f"{out}/MANIFEST.sha256")
    # pairs: one input encoding
    pairs = jl(f"{src}/pairs.json")
    for p in pairs:
        p["a"], p["b"] = side_input(p["a"], large), side_input(p["b"], large)
    jd(pairs, f"{out}/pairs.json")
    # mutants: equivalent = null
    recs = jl(f"{src}/mutants_all.json")
    for m in recs:
        m["equivalent"] = None
        jd(m, f"{out}/mutants/m{m['mid']}.json")
    jd(recs, f"{out}/mutants_all.json")
    # population.json
    if os.path.exists(f"{src}/mull_population.json"):  # large tier: population count + sample
        pop, smp = jl(f"{src}/mull_population.json"), jl(f"{src}/sample.json")
        population = {"population": pop["population"], "run_set": {
            "rule": "uniform sample" if pop["exported"] < pop["population"] else "all",
            "seed": smp.get("seed"), "size": len(recs), "mids": sorted(m["mid"] for m in recs)}}
        os.remove(f"{out}/mull_population.json")
        os.remove(f"{out}/sample.json")
    elif os.path.exists(f"{src}/sample.json"):  # grep: every mutant on a covered line
        smp = jl(f"{src}/sample.json")
        population = {"population": smp["population"], "run_set": {
            "rule": "all mutants on lines the pairs cover", "seed": smp["seed"], "size": len(recs),
            "mids": sorted(m["mid"] for m in recs)}}
        os.remove(f"{out}/sample.json")
    else:
        population = {"population": len(recs), "run_set": {"rule": "all", "size": len(recs),
                                                           "mids": sorted(m["mid"] for m in recs)}}
    population["mull"] = "Mull 0.34.2 (LLVM 15)"
    jd(population, f"{out}/population.json", 1)
    # mr_spec.json
    mrs = sorted({p["mr"] for p in pairs})
    rel = {p["mr"]: p.get("rel") for p in pairs}
    spec = []
    for i, mr in enumerate(mrs):
        if name in ("sqlite", "duckdb"):
            src_paper, desc, relation = DBMS_MRS[mr]
            checker = f"scripts/mull_harness_{name}.sh of {BA}"
        elif name in ("z3", "cvc4"):
            src_paper, desc, relation = SMT_MRS[mr]
            checker = f"scripts/mull_harness_{name}.sh of {BA}"
        elif name == "tvm":
            src_paper, desc, relation = TVM_MRS[mr]
            checker = f"scripts/mull_harness_tvm.sh of {BA}"
        elif name == "grep":
            (src_paper, desc), relation, checker = GREP_MRS[mr], rel[mr], "sir_rel.check (code/factory/release_v1/sir)"
        else:
            src_paper, desc = XIE + ".3", SIR_MRS[name][int(mr[-1]) - 1]
            relation, checker = rel[mr], "sir_rel.check (code/factory/release_v1/sir)"
        spec.append({"id": mr, "source": src_paper, "description": desc, "relation": relation, "checker": checker})
    jd(spec, f"{out}/mr_spec.json", 1)
    # expected_metrics.json
    z = np.load(f"{src}/elements.npz")
    em = jl(f"{src}/elements_meta.json")
    n = {"line": em["n_line"], "branch": em["n_branch"], "func": em["n_func"]}
    valid = {int(k) for k, v in jl(f"{src}/clean.json").items() if v["status"] == "pass"}
    rows = []
    for mr in mrs:
        for s in range(1, 11):
            pids = [p["id"] for p in pairs if p["mr"] == mr and p.get("suite") == s and p["id"] in valid]
            if not pids:
                continue
            ids = set(pids)
            r = {"mr": mr, "suite": s, "valid_pairs": len(pids), **suite_metrics(pids, z, n),
                 "killed": sum(1 for m in recs if ids & set(m.get("kills", []))),
                 "crashed": sum(1 for m in recs if ids & set(m.get("crashes", [])))}
            r["ms"] = r["killed"] / len(recs)
            rows.append(r)
    jd({"formulas": {"line": "|union of covered lines of both sides over the suite| / n_line",
                     "branch": "same with branches / n_branch", "func": "same with functions / n_func",
                     "mc_line": "|union over the suite of (lines of side a XOR lines of side b)| / n_line",
                     "ms": "mutants of the run set killed by at least one valid pair of the suite / size of the run set",
                     "pairs": "valid pairs only (clean.json status pass)"},
        "n": n, "rows": rows}, f"{out}/expected_metrics.json", 1)
    # subject_meta.json: old fields kept, schema fields added
    meta = jl(f"{src}/subject_meta.json")
    cfg = SUBJ[name]
    meta.update({
        "schema_version": SCHEMA,
        "package_version": "1.1.1" if os.path.isdir(f"{src}/faults") else "1.0.2",
        "requires": "mteval >= 0.6 (reader of mteval-package/1)",
        "name": cfg["name"],
        "system": {"name": cfg["name"], "version": cfg["version"], "source_url": cfg["url"], "license": cfg["license"],
                   "text": meta.get("system")},
        "mrs": mrs, "mrs_text": meta.get("mrs"),
        "toolchain": {"image": IMG.get(name, SIR_IMG), "coverage": "gcc 11.4 -O0 --coverage + gcovr 6.0",
                      "mutants": "clang-15 + Mull 0.34.2 mull-ir-frontend-15 / mull-runner-15",
                      "seeded_faults": "clang-15 -O0" if os.path.isdir(f"{src}/faults") else None,
                      "text": meta.get("toolchain")},
        "runtime": cfg.get("runtime", SIR_RUNTIME),
        "counts": {"pairs": meta["pairs"], "valid_pairs": meta["valid_pairs"], "invalid_pairs": meta["invalid_pairs"],
                   "mutants_population": population["population"], "mutants_run": len(recs)},
        "deviations": DEVIATIONS.get(name, []),
        "limitations": list(LIMITATIONS),
        "data_license": "proposed CC-BY-4.0 (pending team decision)",
    })
    both = sum(len(set(m["kills"]) & set(m["crashes"])) for m in recs)
    if both:
        meta["limitations"].append(
            f"{both:,} of {sum(len(m['kills']) for m in recs):,} kill cells are also in crashes (the MR is violated and a "
            "side crashed); for a crash-free mutation score drop pairs that are in crashes from kills")
    if any(m.get("aborted_after_timeouts") for m in recs):
        meta["limitations"].append(
            f"{sum(bool(m.get('aborted_after_timeouts')) for m in recs)} mutants have aborted_after_timeouts: they were "
            f"stopped after {SIR_RUNTIME['max_timeouts_per_mutant']} timeouts and the remaining pairs were not run, so "
            "their kills, crashes and timedout lists are lower bounds")
    stab = kill_stability(name)
    if stab:
        meta["kill_stability"] = stab
    if name == "grep":
        meta["runtime"] = {**SIR_RUNTIME, "container_memory": "3g", "pair_generation_seed": 20261124}
    if name == "tcas":
        # gen_tcas_xie.py's own default seed; the released pairs are reproduced with it, not with 20261124 (checked
        # 13/12/2026 by sir/rebuild_check.sh). Packages built before this fix record 20261124 for tcas.
        meta["runtime"] = {**SIR_RUNTIME, "side_timeout_s": 5, "pair_generation_seed": 20261123}
    jd(meta, f"{out}/subject_meta.json", 1)
    # fetch script: one name
    for old in ("fetch_sir.sh", "fetch_grep_inputs.sh"):
        if os.path.exists(f"{out}/{old}"):
            txt = open(f"{out}/{old}").read().replace("files.sha256", "inputs.sha256")
            os.remove(f"{out}/{old}")
            with open(f"{out}/fetch_inputs.sh", "w") as f:
                f.write(txt)
            os.chmod(f"{out}/fetch_inputs.sh", 0o755)
    if os.path.exists(f"{out}/files.sha256"):
        os.replace(f"{out}/files.sha256", f"{out}/inputs.sha256")
    write_readme(out, name, meta, spec, large)
    write_manifest(out)
    return name


def write_readme(out, name, meta, spec, large):
    roots = ["`{pkg}`: this directory"]
    if os.path.exists(f"{out}/fetch_inputs.sh"):
        roots.append("`{inputs}`: `sir/<program>/inputs/` after `sh fetch_inputs.sh`" if name != "grep"
                     else "`{files}`: `files/` after `sh fetch_inputs.sh`")
    opt = [f for f in ("faults", "realbugs.json", "realbugs_selected.json", "fetch_inputs.sh")
           if os.path.exists(f"{out}/{f}")]
    lines = [
        f"# MTEval {meta['name']} (package {meta['package_version']}, {SCHEMA})", "",
        f"System: {meta['system']['name']} {meta['system']['version']} ({meta['system']['source_url']}), "
        f"license {meta['system']['license']}. Data license: {meta['data_license']}.", "",
        f"{meta['counts']['pairs']} metamorphic test pairs ({meta['counts']['valid_pairs']} valid), "
        f"{meta['counts']['mutants_run']} mutants run out of {meta['counts']['mutants_population']}.", "",
        "## Files", "",
        "| File | Content |", "|---|---|",
        "| `pairs.json` | pairs: `id`, `mr`, `suite` (1-10 original suites, 0 other), `a` / `b` inputs "
        "(`argv`, `stdin`, `file`) |",
        "| `clean.json` | `status` per pair on the original program; only `pass` pairs are valid |",
        "| `elements.npz` | `<id>_<a|b>_line`, `_hits` (floor(log2 count)), `_branch`, `_func`: covered element indices |",
        "| `elements_meta.json` | `n_line` (denominator), `lines` (`file:line` of each index) |",
        "| `mutants_all.json`, `mutants/` | per mutant: `kills`, `crashes`, `timedout` (valid pair ids; a pair can be in "
        "both `kills` and `crashes`), `reached`" + ("" if large else ", `aborted_after_timeouts`") + " |",
        "| `population.json` | how the mutants that were run were chosen |",
        "| `mr_spec.json` | the MRs and their output relations |",
        "| `expected_metrics.json` | reference values per MR and suite; a reader must reproduce them |",
        "| `subject_meta.json` | provenance, toolchain, runtime parameters, deviations |",
        "| `MANIFEST.sha256` | `sha256sum -c MANIFEST.sha256` checks every file |", "",
        "Optional here: " + (", ".join(f"`{f}`" for f in opt) if opt else "none") + ".", "",
        "Input paths start with a root: " + "; ".join(roots) + ".", "",
        "## MRs", "", *[f"* `{m['id']}` ({m['source']}): {m['description']}; relation `{m['relation']}`" for m in spec], "",
        "## Load", "", "```python", "import json, numpy as np",
        "pairs = json.load(open('pairs.json'))", "z = np.load('elements.npz')",
        "valid = {int(k) for k, v in json.load(open('clean.json')).items() if v['status'] == 'pass'}",
        "lines_a = z[f\"{pairs[0]['id']}_a_line\"]", "```", "",
        "## Deviations and limitations", "", *[f"* {d}" for d in meta["deviations"] + meta["limitations"]], "",
        *([f"Kill stability: {meta['kill_stability']['agree']} of {meta['kill_stability']['cells']} re-run cells agree "
           "with the stored outcome (`kill_stability` in `subject_meta.json`).", ""] if meta.get("kill_stability") else []),
        "Produced by the scripts in code/factory/release_v1 of the MTEval repository; runtime parameters are in "
        "`subject_meta.json` (`runtime`).", ""]
    with open(f"{out}/README.md", "w") as f:
        f.write("\n".join(lines))


def write_manifest(out):
    rows = []
    for dp, dn, fns in os.walk(out):
        dn.sort()
        for fn in sorted(fns):
            if fn == "MANIFEST.sha256" and dp == out:
                continue
            p = os.path.join(dp, fn)
            with open(p, "rb") as f:
                rows.append(f"{hashlib.sha256(f.read()).hexdigest()}  {os.path.relpath(p, out)}")
    with open(f"{out}/MANIFEST.sha256", "w") as f:
        f.write("\n".join(rows) + "\n")


def check(out):
    """Invariants of the schema; raises AssertionError on the first violation."""
    req = ["README.md", "subject_meta.json", "mr_spec.json", "pairs.json", "clean.json", "elements.npz",
           "elements_meta.json", "mutants_all.json", "population.json", "expected_metrics.json", "MANIFEST.sha256"]
    for f in req:
        assert os.path.exists(f"{out}/{f}"), f"missing {f}"
    meta, pairs, clean = jl(f"{out}/subject_meta.json"), jl(f"{out}/pairs.json"), jl(f"{out}/clean.json")
    assert meta["schema_version"] == SCHEMA
    assert [p["id"] for p in pairs] == list(range(len(pairs))), "pair ids not 0..n-1"
    assert set(clean) == {str(p["id"]) for p in pairs}, "clean.json keys differ from pair ids"
    for p in pairs:
        for s in "ab":
            assert set(p[s]) == {"argv", "stdin", "file"}, p["id"]
    valid = {int(k) for k, v in clean.items() if v["status"] == "pass"}
    assert meta["counts"]["valid_pairs"] == len(valid)
    ids = {m["id"] for m in jl(f"{out}/mr_spec.json")}
    assert ids == {p["mr"] for p in pairs}, "mr_spec ids differ from pair MRs"
    recs = jl(f"{out}/mutants_all.json")
    assert len(recs) == meta["counts"]["mutants_run"] == jl(f"{out}/population.json")["run_set"]["size"]
    for m in recs:
        assert set(m["kills"]) | set(m["crashes"]) | set(m["timedout"]) <= valid, m["mid"]
        assert "equivalent" in m
    listed = {ln.split("  ", 1)[1] for ln in open(f"{out}/MANIFEST.sha256").read().splitlines()}
    present = {os.path.relpath(os.path.join(dp, f), out) for dp, _, fs in os.walk(out) for f in fs} - {"MANIFEST.sha256"}
    assert listed == present, f"MANIFEST differs: {sorted(listed ^ present)[:5]}"
    return {"subject": meta["subject"], "pairs": len(pairs), "valid": len(valid), "mutants": len(recs),
            "metric_rows": len(jl(f"{out}/expected_metrics.json")["rows"])}


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        print(json.dumps(check(sys.argv[2])))
    else:
        convert(sys.argv[1], sys.argv[2])
        print(json.dumps(check(sys.argv[2])))
