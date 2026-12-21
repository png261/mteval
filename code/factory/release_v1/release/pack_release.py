#!/usr/bin/env python3
"""Build one MTEval release package (v1, 24/11/2026) from verified server data. Reads the source dirs, never writes them.
usage: pack_release.py SUBJECT OUT_ROOT
Ground truth is restricted to valid pairs (clean.json status == pass): kills, crashes and timedout lists of every
mutant are intersected with the valid set. Counts before/after go to subject_meta.json."""
import hashlib, json, os, shutil, sys

H = os.path.expanduser("~")
D = f"{H}/mc-validity/rq2/data"
SIR_MIRROR = "https://github.com/xuexuehan/Siemens-suite/raw/4c5c26a"
SIR_SHA = {"tcas": ("tcas_2.0.tar.gz", "09bad34cb8f25951891a398728663677498552c1185089a4f211f26a70c2dc0a"),
           "totinfo": ("totinfo_2.0.tar.gz", "5f67edc5a04396c1690321d56a70c642c1f764199787373067c0980046aee7bd"),
           "replace": ("replace_2.1.tar.gz", "5660c7cb090684016c44dce4a848612863aaf87e821c3d933563aef22f693557"),
           "schedule": ("schedule_2.0.tar.gz", "aea65b16810930f6016c29ed7cafdf31b92a48cd478fc0b872aec341dd0a8c95"),
           "schedule2": ("schedule2_2.0.tar.gz", "108c7cd89f73be9a78eb8c67f176b7c0709c6236b0ee206ab277161bfdbd4513"),
           "printtokens": ("printtokens_2.0.tar.gz", "c8b2acc0c82443c2302e7cbb0c861db7ec0b76f0d9424a120e32b02419839eae"),
           "printtokens2": ("printtokens2_2.0.tar.gz", "818dbc817a4709a7b1d5964d2866d2395e195c5a414b90f33171a32999fba0a0")}
# grep pairs read 10 files as @F/<name>: 7 Siemens program sources (tarball, path in it) and 3 files of SIR grep v5
GREP_SIEMENS = {"tcas.c": ("tcas_2.0.tar.gz", "09bad34cb8f25951891a398728663677498552c1185089a4f211f26a70c2dc0a", "tcas"),
                "tot_info.c": ("totinfo_2.0.tar.gz", "5f67edc5a04396c1690321d56a70c642c1f764199787373067c0980046aee7bd", "totinfo"),
                "replace.c": ("replace_2.1.tar.gz", "5660c7cb090684016c44dce4a848612863aaf87e821c3d933563aef22f693557", "replace"),
                "schedule.c": ("schedule_2.0.tar.gz", "aea65b16810930f6016c29ed7cafdf31b92a48cd478fc0b872aec341dd0a8c95", "schedule"),
                "schedule2.c": ("schedule2_2.0.tar.gz", "108c7cd89f73be9a78eb8c67f176b7c0709c6236b0ee206ab277161bfdbd4513", "schedule2"),
                "print_tokens.c": ("printtokens_2.0.tar.gz", "c8b2acc0c82443c2302e7cbb0c861db7ec0b76f0d9424a120e32b02419839eae", "printtokens"),
                "print_tokens2.c": ("printtokens2_2.0.tar.gz", "818dbc817a4709a7b1d5964d2866d2395e195c5a414b90f33171a32999fba0a0", "printtokens2")}
CTC = "https://raw.githubusercontent.com/psuplus/CtChecker/b4bcaead3e07f863ffc6414c538fef6c056d146c/ResearchTests/SIR/grep"
GREP_CTC = {"grep0.dat": "inputs/grep0.dat", "grep1.dat": "inputs/grep1.dat", "grep.c": "versions.alt/versions.seeded/v5/grep.c"}
SMT_MRS = ("YinYang semantic fusion (fusion_sat, fusion_unsat) and SAE (smtfuzz e270740 mutation.py): 3 MRs, as in the "
           "artifact of Ba et al. (ISSTA 2026, github.com/nus-test/metamorphic_coverage @5d52863). SAE follow-ups add random "
           "check-sat-assuming cubes, so SAE kills are false alarms by design (Ba et al. report its mutation score as N/A): "
           "use SAE pairs for coverage and MC only")
SUBJ = {
    "sqlite": dict(tier="large", src=f"{D}/analysis_sqlite", kit=f"{D}/sqlite",
                   extras=["sql", "prefix.sql", "sqlite3.c", "sample.json", "cov_meta.json"],
                   system="SQLite, commit 0450236c (amalgamation sqlite3.c included, public domain)",
                   mrs="SQLancer TLP (where, groupby, having, distinct, aggregate) and NoREC: 6 MRs, as in the artifact of Ba et al. (ISSTA 2026, github.com/nus-test/metamorphic_coverage @5d52863)",
                   mutants="Mull 0.34 (cxx_default), seeded sample of 2,000 mutants (seed 2026) from the population in mull_population.json"),
    "duckdb": dict(tier="large", src=f"{D}/analysis_duckdb", kit=f"{D}/duckdb",
                   extras=["sql", "sample.json", "cov_meta.json"],
                   system="DuckDB v0.5.1 (source not included; MIT, github.com/duckdb/duckdb/releases/tag/v0.5.1)",
                   mrs="SQLancer TLP (where, groupby, having, distinct, aggregate) and NoREC: 6 MRs, as in the artifact of Ba et al. (ISSTA 2026, github.com/nus-test/metamorphic_coverage @5d52863)",
                   mutants="Mull 0.34 (cxx_default), seeded sample of 2,000 mutants (seed 2026); 1,995 run, 5 hang (k1089, k1228, k1293, k1713, k1892) and are not included"),
    "z3": dict(tier="large", src=f"{D}/analysis_z3", kit=f"{D}/z3",
               extras=["sql", "sample.json", "cov_meta.json"],
               system="Z3 commit 3049f57 (source not included; MIT, github.com/Z3Prover/z3)",
               mrs=SMT_MRS,
               mutants="Mull 0.34 (cxx_default), seeded sample of 2,000 of 6,628 mutants (seed 2026); 380 on covered lines"),
    # 29/11: mutants of libcvc4.so too (code/factory/release_v1/large/cvc4_lib: run.sh, make_analysis.py builds src);
    # coverage, pairs and baseline are those of analysis_cvc4 (symlinked), kit cvc4_lib has the libcvc4 sample.json
    "cvc4": dict(tier="large", src=f"{H}/chi/cvc4_lib/analysis", kit=f"{D}/cvc4_lib",
                 extras=["sql", "sample.json", "cov_meta.json"],
                 system="CVC4 commit 40eac7f (github.com/CVC4/CVC4-archived; source not included)",
                 mrs=SMT_MRS,
                 mutants="Mull 0.34 (cxx_default), seeded sample of 2,000 of 21,181 mutants (seed 2026); 599 on covered lines. "
                         "The population includes the mutants in libcvc4.so (mull-runner --ld-search-path /app/cvc4_mull/build/src), "
                         "the solver core; the artifact of Ba et al. runs mull-runner without it and has only the 125 mutants of "
                         "the cvc4 executable (src/main, command-line driver)"),
    # clean: baseline of kit tvm/v2 (HOME=/tmp; kit v1 ran with HOME=/ and every pair passed trivially, rq2/LOG.md 20/11)
    # scan: per-pair class of rq2/code/tvm_illformed.py on kit tvm/v2 (ok, illformed, bothfail, onefail)
    "tvm": dict(tier="large", src=f"{D}/analysis_tvm", kit=f"{D}/tvm",
                clean=f"{H}/mc_build/tvm_v2_clean/clean.json", scan=f"{H}/mc_build/tvm_illformed/scan.json",
                extras=["sql", "sample.json", "cov_meta.json"],
                system="Apache TVM commit 124813f (source not included; Apache-2.0, github.com/apache/tvm)",
                mrs="HirGen 322f22f (Ma et al., ISSTA 2023) mutation and optimization: 2 MRs, as in the artifact of Ba et al. "
                    "(ISSTA 2026, github.com/nus-test/metamorphic_coverage @5d52863). Ba et al. report the mutation score of "
                    "optimization as N/A (high false alarms): use optimization pairs for coverage and MC only",
                mutants="Mull 0.34 (cxx_default) on libtvm.so, seeded sample of 2,000 of 10,396 mutants (seed 2026); 402 on "
                        "covered lines, 397 run; 5 (k399, k574, k611, k1489, k1706) were stopped unfinished after ~10 h and are "
                        "not included"),
    "tcas": dict(tier="small", src=f"{H}/sir_build/release/tcas", extras=[]),
    "totinfo": dict(tier="small", src=f"{H}/sir_build/release/totinfo", extras=[]),
    "replace": dict(tier="small", src=f"{H}/chi/mteval_release/replace_build", extras=[]),
    "schedule": dict(tier="small", src=f"{H}/chi/mteval_release/schedule_build", extras=[]),
    "schedule2": dict(tier="small", src=f"{H}/chi/mteval_release/schedule2_build", extras=[]),
    "printtokens": dict(tier="small", src=f"{H}/chi/mteval_release/printtokens_build", extras=[]),
    "printtokens2": dict(tier="small", src=f"{H}/chi/mteval_release/printtokens2_build", extras=[]),
    "grep": dict(tier="medium", src=f"{H}/chi/mteval_release/grep_build", extras=[],
                 system="SIR grep v5 (GNU grep 2.4.2, seeded faults off) from github.com/psuplus/CtChecker @b4bcaea, "
                        "ResearchTests/SIR/grep (source and input files NOT included; fetch_grep_inputs.sh downloads the 10 "
                        "input files into files/ and checks SHA-256)",
                 mrs="Xie, Wong, Chen, Xu, IST 55(5) 2013, Sec. 4.1.1 (MR1-3) and Cao, Zhou, Chen, QSIC 2013 (grep MR1, MR3, "
                     "MR6): 6 MRs, output equality, run with LC_ALL=C and -E. Cao MR2/5/8 are not equivalences in grep's syntax "
                     "and MR4/7/9/10 need a three-run pipeline; they are left out. Source tests: regular expressions x 10 input "
                     "files (2 SIR grep inputs, grep.c, 7 Siemens program sources), as in Cao et al.",
                 mutants="Mull 0.34 (cxx_all): the 1,586 of 2,986 mutants that lie on lines the pairs cover (sample.json). "
                         "From 27/11/2026 the stdout of each run is capped at 16 MB and a side over the cap counts as a crash; "
                         "mutant k2947 (fwrite length lim+beg) wrote enough to run the old in-memory runner out of memory. "
                         "The first 1,564 mutants ran before the cap, which only matters for sides writing more than 16 MB"),
}
for s in SIR_SHA:
    SUBJ[s].update(system=f"SIR Siemens suite {SIR_SHA[s][0]} (source and SIR inputs NOT included; fetch_sir.sh downloads them from a public mirror and checks SHA-256)",
                   mrs="Xie, Wong, Chen, Xu, Information and Software Technology 55(5), 2013, Sec. 4.1.3 (3 MRs)",
                   mutants="Mull 0.34 (cxx_all), full population; field cxx_default marks the cxx_default subset where present")
SUBJ["schedule"]["mrs"] += (". Deviation: MR1 and MR2 use ratio 0.999 where the paper gives 1.00. SIR schedule picks the "
                            "process at index (int)(count*ratio+1), so 1.00 points past the end of the queue and the "
                            "follow-up command does nothing. 482 of 6,033 pairs still violate the relation on the original "
                            "(MR1 131, MR2 172, MR3 179), e.g. MR1 when no process is running: QUANTUM_EXPIRE does nothing but "
                            "BLOCK + UNBLOCK revives an earlier blocked process. They are invalid in clean.json")

name, OUT_ROOT = sys.argv[1], sys.argv[2]
cfg = SUBJ[name]
src, out = cfg["src"], os.path.join(OUT_ROOT, f"mteval_{name}_v1")
assert not os.path.exists(out), f"{out} exists"
os.makedirs(f"{out}/mutants")
jl = lambda p: json.load(open(p))

for f in ("clean.json", "elements.npz", "elements_meta.json", "mull_population.json", "sample.json"):
    if os.path.exists(f"{src}/{f}"):
        shutil.copy2(f"{src}/{f}", f"{out}/{f}")
if os.path.isdir(f"{src}/fu"):
    shutil.copytree(f"{src}/fu", f"{out}/fu")

pairs = jl(f"{src}/pairs.json")
if "kit" in cfg:  # add input paths of both sides from the kit
    kp = {p["id"]: p for p in jl(f"{cfg['kit']}/pairs.json")}
    for p in pairs:
        k = kp[p["id"]]
        assert k["name"] == p["name"] and k["mr"] == p["mr"], p
        p["a"], p["b"] = k["a"], k["b"]
    for e in cfg["extras"]:
        s = f"{cfg['kit']}/{e}"
        (shutil.copytree if os.path.isdir(s) else shutil.copy2)(s, f"{out}/{e}")
json.dump(pairs, open(f"{out}/pairs.json", "w"))

clean = jl(cfg.get("clean", f"{src}/clean.json"))
assert set(clean) == {str(p["id"]) for p in pairs}, "clean.json keys differ from pair ids"
# A pass pair with an empty coverage side is a measurement failure (the gcov binary hit the artifact's 5 s timeout
# and never wrote its counters; Z3 pairs 346, 862): MC would count the whole other side. Mark it invalid.
import numpy as np
z = np.load(f"{out}/elements.npz")
cov_empty = sorted(int(k) for k, v in clean.items() if v["status"] == "pass"
                   and any(z[f"{k}_{s}_line"].size == 0 for s in "ab"))
for k in cov_empty:
    clean[str(k)] = {**clean[str(k)], "status": "cov_empty", "harness_status": "pass"}
ill = None
if "scan" in cfg:  # TVM: exit codes and class of both sides on the original (one run); valid pairs stay as the artifact defines them
    sc = jl(cfg["scan"])
    assert set(sc) == set(clean)
    for k, r in sc.items():
        assert (r["cls"] == "onefail") == (clean[k]["status"] == "fail"), k  # scan agrees with the baseline
        clean[k]["side_exit"] = [r["a"]["code"], r["b"]["code"]]
        clean[k]["program_class"] = r["cls"]
    ill = {c: sorted(int(k) for k, r in sc.items() if r["cls"] == c and clean[k]["status"] == "pass")
           for c in ("illformed", "bothfail")}
json.dump(clean, open(f"{out}/clean.json", "w"))
valid = {int(k) for k, v in clean.items() if v["status"] == "pass"}
stat = dict(mutants=0, killed_before=0, killed_after=0, crashed_after=0, kill_cells_removed=0, mutants_changed=0)
# SQLite kills were run with a fork-server; verify_kills.py (28/11/2026) re-ran every stored kill with the plain Mull
# binary and the artifact harness. Kills it does not reproduce are dropped (k754 shell.c:690 hangs on the plain binary).
VER = f"{H}/chi/mteval_release/verify_sqlite_2811/verify.jsonl"
not_repro = None
if name == "sqlite":
    vr = [json.loads(line) for line in open(VER)]
    not_repro = {r["k"]: set(r["dropped"]) for r in vr}
    assert len(not_repro) == len(vr), "duplicate mutant in verify.jsonl"
    stat["kill_cells_not_reproduced"] = 0
# SIR: sir_pack.py drops the kill phase's aborted_after_timeouts flag (mutant stopped after max_timeouts_per_mutant
# timeouts, later pairs not run, so its kills are a lower bound); read it back from the kill phase record.
raw_mut = None
if cfg["tier"] != "large":
    raw_mut = f"{H}/sir_build/out/tcas_xie/mutants" if name == "tcas" else f"{H}/sir_build/pairs/{name}_xie/mutants"
    stat["aborted_after_timeouts"] = 0
recs = []
for fn in sorted(os.listdir(f"{src}/mutants")):
    m = jl(f"{src}/mutants/{fn}")
    if raw_mut:
        m["aborted_after_timeouts"] = bool(jl(f"{raw_mut}/{m['mid']}.json").get("aborted_after_timeouts", False))
        stat["aborted_after_timeouts"] += m["aborted_after_timeouts"]
    stat["mutants"] += 1
    stat["killed_before"] += bool(m.get("kills"))
    changed = False
    if not_repro is not None and m.get("kills"):
        assert m["mid"] in not_repro, f"mutant {m['mid']} has kills but was not verified"
        drop = not_repro[m["mid"]]
        if drop:
            m["kills"] = [x for x in m["kills"] if x not in drop]
            m["kills_not_reproduced"] = sorted(drop)
            stat["kill_cells_not_reproduced"] += len(drop)
            changed = True
    for key in ("kills", "crashes", "timedout"):
        v = m.get(key)
        if isinstance(v, list):
            keep = sorted(x for x in v if x in valid)
            if len(keep) != len(v):
                changed = True
                if key == "kills":
                    stat["kill_cells_removed"] += len(v) - len(keep)
            m[key] = keep
    stat["mutants_changed"] += changed
    stat["killed_after"] += bool(m.get("kills"))
    stat["crashed_after"] += bool(m.get("crashes"))
    json.dump(m, open(f"{out}/mutants/{fn}", "w"))
    recs.append(m)
json.dump(recs, open(f"{out}/mutants_all.json", "w"))

# SIR seeded faults (phase "faults" of sir_pipeline.py / sir_tcas_pipeline.py): pair names -> package ids
fsrc = f"{H}/sir_build/out/tcas_xie/faults" if name == "tcas" else f"{H}/sir_build/pairs/{name}_xie/faults"
seeded = None
if cfg["tier"] != "large" and os.path.isdir(fsrc):
    ids = {p["name"]: p["id"] for p in pairs}
    os.makedirs(f"{out}/faults")
    frecs = []
    for fn in sorted(os.listdir(fsrc)):
        r = jl(f"{fsrc}/{fn}")
        rec = {"version": r["version"], "defines": r.get("defines", []), "built": r["built"],
               "kills": sorted(ids[x] for x in r["killed"]), "crashes": sorted(ids[x] for x in r["crashed"]),
               "timedout": sorted(ids[x] for x in r["timedout"]),
               "aborted_after_timeouts": r.get("aborted_after_timeouts", False)}
        assert set(rec["kills"] + rec["crashes"] + rec["timedout"]) <= valid, fn
        json.dump(rec, open(f"{out}/faults/{fn}", "w"))
        frecs.append(rec)
    ctrl = [r for r in frecs if r["version"] == "orig"]
    assert len(ctrl) == 1 and not (ctrl[0]["kills"] or ctrl[0]["crashes"] or ctrl[0]["timedout"]), "control build"
    fv = [r for r in frecs if r["version"] != "orig"]
    seeded = {"what": "SIR seeded (hand-written) faults: each faulty version (SIR versions.alt/versions.orig/vN; grep: the "
                      "FaultSeeds.h macro of v5) built with clang-15 -O0 and run on every valid pair; kills = the MR is "
                      "violated. faults/orig.json is the control: the original program built the same way, no kills",
              "versions": len(fv), "detected": sum(bool(r["kills"]) for r in fv),
              "undetected": [r["version"] for r in fv if not r["kills"]], "not_built": [r["version"] for r in fv if not r["built"]]}
    if name == "grep":
        seeded["note"] = ("v5 has one seeded fault (FAULTY_F_DG_1, in the directory-reading code used by grep -r); "
                          "no pair executes those lines, so no pair can detect it")

# SQLite real bugs (~/chi/sqlite_realbugs: SQLancer public bug list + mc-validity realbugs.py on the kit's pairs)
RB = f"{H}/chi/sqlite_realbugs"
real = None
if name == "sqlite" and os.path.exists(f"{RB}/realbugs.json"):
    rb, sel, rep = jl(f"{RB}/realbugs.json"), jl(f"{RB}/selected.json"), jl(f"{RB}/repro.json")
    assert {p["id"] for p in pairs} == set(range(len(pairs)))
    for k, v in rb.items():
        if v.get("status") == "ok":
            assert set(v["detect"]) <= valid, k
            v["bug_test_reproduces"] = rep[k]["reproduces"]
    json.dump(rb, open(f"{out}/realbugs.json", "w"))
    json.dump(sel, open(f"{out}/realbugs_selected.json", "w"), indent=1)
    okb = [v for v in rb.values() if v.get("status") == "ok"]
    real = {"what": "historical SQLite logic bugs found by SQLancer (github.com/sqlancer/bugs, bugs.json: dbms SQLite, "
                    "status fixed, oracle NoREC / PQS / TLP; 2019-2020). Per bug, the parent of the first fix check-in "
                    "(buggy) and the last fix check-in (fixed) are built from sqlite.org and every valid pair runs on both "
                    "(mc-validity realbugs.py @52e6642). A pair DETECTS the bug when its MR is violated on the buggy build "
                    "and holds on the fixed one; 'na' = the pair errors or crashes on either build (these builds are from "
                    "2019-2020, the pairs were generated for 0450236c). realbugs_selected.json: bug list with check-ins, "
                    "report test and links",
            "bugs": len(rb), "run": len(okb), "detected": sum(bool(v["detect"]) for v in okb),
            "bug_test_reproduces": sum(v["bug_test_reproduces"] for v in okb)}

mrs = sorted({p["mr"] for p in pairs})
meta = {"subject": name, "tier": cfg["tier"], "release": "MTEval v1 (2026-11-24)", "system": cfg["system"],
        "mrs": cfg["mrs"], "mr_labels": mrs, "mutants": cfg["mutants"],
        "pairs": len(pairs), "valid_pairs": len(valid), "invalid_pairs": len(pairs) - len(valid),
        "cov_empty_pairs": {"ids": cov_empty, "note": "harness pass, but one side has no coverage (gcov binary hit the "
                            "5 s timeout); status cov_empty in clean.json, excluded from valid pairs"},
        "fields": {"reached": "number of pairs (valid or not) whose a or b side executes the mutated line, as run by "
                              "the mutant runner; kills, crashes and timedout list valid pairs only"},
        "ground_truth": {"kill": "the MR is violated on the mutant (both sides run on the mutant, outputs checked with the MR relation)",
                         "restricted_to_valid_pairs": True, **stat},
        "toolchain": "gcc 11.4 + gcovr 6.0 (coverage), clang-15 + Mull 0.34 (mutants), Docker images of the artifact"}
if not_repro is not None:
    meta["kill_verification"] = (
        "kills were first run with a fork-server (prefix executed once, sides forked). On 28/11/2026 every stored kill was "
        "re-run with the plain Mull binary and the artifact harness (verify_kills.py, side timeout 60 s); kills not reproduced "
        "are removed from kills and listed in kills_not_reproduced (count: ground_truth.kill_cells_not_reproduced). "
        "k754 (cxx_mul_to_div shell.c:690, local_getline) hangs on the plain binary, so all its 2,391 fork-server kills are dropped")
if ill is not None:
    meta["program_classes"] = {
        "what": "both sides of every pair run once on the original TVM (rq2/code/tvm_illformed.py, kit tvm/v2); "
                "clean.json has side_exit and program_class per pair. illformed: a side exits non-zero with 'Cannot find "
                "global var' (HirGen mutation: the follow-up calls a function added to mod but not to mutated_mod, so it "
                "stops at once while side a runs on); bothfail: both sides exit non-zero for another reason. Both pass "
                "the exit-code oracle of the artifact and are valid here; drop them for a stricter pair set",
        "illformed_valid_pairs": ill["illformed"], "bothfail_valid_pairs": ill["bothfail"]}
if seeded:
    meta["seeded_faults"] = seeded
if real:
    meta["real_bugs"] = real
json.dump(meta, open(f"{out}/subject_meta.json", "w"), indent=1)

if name in SIR_SHA:
    tar, sha = SIR_SHA[name]
    open(f"{out}/fetch_sir.sh", "w").write(f"""#!/bin/sh
# Downloads the SIR package for {name} from a public mirror and checks SHA-256. SIR objects are not redistributed here.
# Pairs reference SIR inputs as "inputs:<path>" (relative to sir/<program>/inputs/ after this script runs) and our
# follow-up inputs as "fu:<name>" (fu/ in this package). tcas pairs carry their arguments inline.
set -e
curl -fsSL -o {tar} {SIR_MIRROR}/{tar}
echo "{sha}  {tar}" | sha256sum -c -
mkdir -p sir && tar -xzf {tar} -C sir
""")
    os.chmod(f"{out}/fetch_sir.sh", 0o755)
if name == "grep":
    files = f"{H}/sir_build/pairs/grep_xie/files"
    sha = {f: hashlib.sha256(open(f"{files}/{f}", "rb").read()).hexdigest() for f in sorted(os.listdir(files))}
    assert set(sha) == set(GREP_SIEMENS) | set(GREP_CTC), sorted(sha)
    open(f"{out}/files.sha256", "w").write("".join(f"{h}  files/{f}\n" for f, h in sha.items()))
    sh = ["#!/bin/sh",
          "# Downloads the 10 input files that grep pairs reference as @F/<name> into files/ and checks SHA-256.",
          "# SIR objects are not redistributed here. Run from this directory.",
          "set -e", "mkdir -p files sir"]
    for f, (tar, tsha, d) in GREP_SIEMENS.items():
        sh += [f"[ -f sir/{tar} ] || curl -fsSL -o sir/{tar} {SIR_MIRROR}/{tar}",
               f'echo "{tsha}  sir/{tar}" | sha256sum -c -',
               f"tar -xzf sir/{tar} -C sir",  # whole tarball: replace_2.1 stores its paths as ./replace/...
               f"cp sir/{d}/source.alt/source.orig/{f} files/{f}"]
    for f, path in GREP_CTC.items():
        sh += [f"curl -fsSL -o files/{f} {CTC}/{path}"]
    sh += ["sha256sum -c files.sha256"]
    open(f"{out}/fetch_grep_inputs.sh", "w").write("\n".join(sh) + "\n")
    os.chmod(f"{out}/fetch_grep_inputs.sh", 0o755)

# MANIFEST last
lines = []
for dp, dn, fns in os.walk(out):
    dn.sort()
    for f in sorted(fns):
        p = os.path.join(dp, f)
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        lines.append(f"{h}  {os.path.relpath(p, out)}")
open(f"{out}/MANIFEST.sha256", "w").write("\n".join(lines) + "\n")
print(json.dumps({"subject": name, "files": len(lines), **stat, "valid_pairs": len(valid), "pairs": len(pairs)}))
