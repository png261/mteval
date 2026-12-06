# MTEval v1: scripts that produced the release data

These are the scripts that produced the MTEval v1 preview packages (Zenodo draft 24424157). They were copied unchanged
from the build server on 27/11/2026. The scripts expect the server layout described below (`$HOME/sir_build`,
`$HOME/sir_mirror`, `$HOME/mc-validity`). They have not yet been run on a clean machine.

## Pinned inputs

| Input | Version |
|---|---|
| Ba et al. artifact (Metamorphic Coverage, ISSTA 2026) | github.com/nus-test/metamorphic_coverage @ 5d52863 |
| Large-tier pipeline (kit build, mutant runner, analysis) | github.com/png261/mc-validity @ 52e6642 (branch rq2/main) |
| Docker image `dc_sqlite`, used for every SIR run | built by `./mc kit build sqlite` in mc-validity @ 52e6642; image ID `sha256:113fd8ddc673abf59ec34b93f63c9cb8fe48612aae598f9b60b0c777f2e29175` (gcc 11.4, gcovr 6.0, clang-15, Mull 0.34.2) |
| SIR Siemens programs (v2.0, replace v2.1) | github.com/xuexuehan/Siemens-suite @ 4c5c26a; SHA-256 of each tarball in `sir/SIR_MIRROR_SHA256SUMS` |
| SIR grep (v5, GNU grep 2.4.2) | github.com/psuplus/CtChecker @ b4bcaea, `ResearchTests/SIR/grep` |

## Layout

```
sir/       small and medium tier (SIR programs, grep)
release/   packaging, audit and Zenodo upload
large/     large tier (SQLite, DuckDB, Z3, CVC4): wrappers around mc-validity
```

### sir/

| Script | Role |
|---|---|
| `sir_gen.py` | Generates MR pairs for a SIR program from its test universe (Xie et al. 2013, 3 MRs). `sir_gen.py PROG UNIVERSE INPUTS_DIR ORIG_EXE OUT_DIR [SEED]` |
| `gen_tcas_xie.py`, `sir_tcas_pipeline.py`, `run_tcas.sh` | Same for tcas, which takes its input as arguments |
| `grep_gen.py`, `run_grep.sh` | grep: 6 MRs (Xie 2013 MR1-3, Cao 2013 MR1, 3, 6); 1,586 of 2,986 mutants sampled (seed 2026) |
| `grep_gen_ren.py`, `run_grep_ren.sh` | grep, supplementary set (not in v1): 4 MRs of Ren et al., IST 2026 (artifact github.com/BUAA-SUT/EMS, MR5, MR7, MR8, MR12), 500 pairs each, on grep_xie's regexes, input files and mutant sample. Output dir `pairs/grep_ren`. `CORES="a b c" bash run_grep_ren.sh` runs the kill phase as one `K_SHARD` container per core |
| `sir_rel.py` | Output relation of each MR (equality, count, subset; `sub` = the lines of one side are a sub-multiset of the other's, or `-c` counts compare, for the Ren et al. MRs) |
| `sir_pipeline.py` | Phases `build`, `list`, `cov`, `clean`, `kill`; runs inside `dc_sqlite`. All phases resume where they stopped |
| `run_sir_prog.sh`, `run_sir_all.sh` | Runs the phases for one program, or for all, on core `$SIR_CPU` |
| `mull_all.yml` | Mull mutator set (`cxx_all`) |
| `faultmatrix.py`, `grep_faultmatrix.py`, `run_fm_all.sh`, `grep_fm_all.sh` | Rebuild SIR's fault matrix (original vs each seeded faulty version) and compare it with `info/fault-matrix`. Checks the harness and build |
| `paper_checks.py` | Cao et al. 2013 and Ba et al. 2026 claims on a packaged subject |
| `sir_pack.py` | Converts a pipeline output directory into the large-tier format (`elements.npz`, `mutants/`, ...). With `sample.json` (grep) it keeps only the mutants that were run |
| `summ_kill.py` | Kill summary |
| `run_schedule_r0999.sh` | The schedule rerun with ratio 0.999 (see Deviations) |
| `run_all_teammate.sh` | The off-server runner given to a teammate for print_tokens and print_tokens2 |

Environment variables used in the runs: `T_SIDE=2` (seconds per side), `MAX_TO=50` (stop a mutant after 50
timed-out pairs), `--memory 2g` (`3g` for grep), one core per program.

### release/

| Script | Role |
|---|---|
| `pack_release.py SUBJECT OUT_ROOT` | Builds `mteval_<subject>_v1/`. Keeps only valid pairs in the kill data, marks pairs with an empty coverage side as `cov_empty`, writes `subject_meta.json`, `fetch_sir.sh` (SIR) and `MANIFEST.sha256` |
| `run_pack.sh` | Packs and tars a list of subjects |
| (grep) | `pack_release.py grep` also writes `fetch_grep_inputs.sh` and `files.sha256`: the 10 files grep pairs read as `@F/<name>` are downloaded from the SIR mirror and CtChecker, not shipped |
| `audit_bench.py NAME DIR` | Consistency audit of a package (JSON report) |
| `add_counts.py PKG_DIR RAW [WORKERS]` | Adds raw gcov counts (`<id>_<s>_line_count`, `_branch_count`) to a schema-v1 package from the raw coverage (SIR: `cov.jsonl`; large tier: the `json/<prog>/...` `.cov.gz` files). Re-derives `_line`, `_branch`, `_hits` first and aborts on any difference; old `elements.npz` members are kept byte for byte; bumps the minor version, rewrites README row and MANIFEST |
| `check_package.py TARBALL WORK [--inputs]` | Independent check of a tarball: MANIFEST, schema, `expected_metrics.json`, and the count arrays when present |
| `zen_upload.py` | Zenodo draft helper (`info`, `put`, `replace`, `desc`, `subst`). Reads the token from stdin, never from argv or disk |

### large/

`run_analysis_<subject>.sh` runs `./mc analysis` and `./mc repro` of mc-validity. The comparison with Table 4 of Ba
et al. is in their logs. `harness_check_cwdfix.py` is the CVC4 kit check run from the right working directory
(the official `harness_check.py` needs that fix).

Kit build, verify and the mutant run are mc-validity commands (`./mc kit build`, `./mc kit verify`, `./mc mutants`).
The mutant run uses 2,000 mutants sampled with seed 2026 (CVC4: all 125).

## Steps for one SIR program

```bash
# 1. mirror: tarballs from the SIR mirror, checked against sir/SIR_MIRROR_SHA256SUMS, unpacked into ~/sir_mirror/x/<prog>
# 2. pairs
docker run ... dc_sqlite python3 sir_gen.py <prog> <universe> <inputs> <orig_exe> /w/pairs/<prog>_xie
# 3. coverage, clean, kill (resumable)
SIR_CPU=<core> bash run_sir_prog.sh <prog> build list cov clean kill
# 4. package and audit
python3 sir_pack.py ~/sir_build/pairs/<prog>_xie <build_dir> <prog>
python3 pack_release.py <prog> out && tar -czf mteval_<prog>_v1.tar.gz -C out mteval_<prog>_v1
python3 audit_bench.py <prog> out/mteval_<prog>_v1 > audit_<prog>.json
# 5. kill stability sample (kill_stability in subject_meta.json): 200 stored cells re-run with the same binary and timeout.
#    Results used by to_schema_v1.py are in release/stability_2711/ (<prog>.json; <subject>_large_<i>.json per suite).
python3 sir/kill_stability.py <prog_dir> <mull_binary> 200 > release/stability_2711/<prog>.json   # SIR, inside the run container
python3 large/stab_large.py <mull_code_dir> <out_dir> <n> > release/stability_2711/<subject>_large_<i>.json  # large tier, inside dc_<subject>
```

## Deviations and changes during the runs

- **schedule:** MR1 and MR2 use ratio 0.999 where Xie et al. give 1.00. SIR schedule picks index
  `(int)(count*ratio+1)`, so 1.00 points past the end of the queue and the follow-up does nothing. schedule2 clamps
  the index and is not affected.
- **`sir_pipeline.py` `run()`, changed 27/11/2026:** stdout now goes to a file capped at 16 MB. Above the cap the side
  gets SIGXFSZ and counts as a crash. Before, stdout was read into memory, and grep mutant k2947 (`fwrite` length
  `lim+beg`) got the 3 GB container OOM-killed. tcas, tot_info, replace, schedule, schedule2 (its kill phase
  started at 05:50, before the change) and the first 1,564 grep mutants ran with the old code. The teammate bundles for schedule2, print_tokens and print_tokens2 also carry the old code.
  The two versions differ only when a side writes more than 16 MB. To reproduce the released kill data of those
  programs, run the kill phase with `OUT_CAP=0` (old runner: stdout read into memory, no cap). With the cap,
  print_tokens differs at m2, m45, m69, m92, m98 (crash at 16 MB instead of timeout), and m45 takes hours on one core.
- **schedule vs schedule2 ratio:** before 29/11/2026 `sir_gen.py` wrote 0.999 for both programs, so it did not
  regenerate the released schedule2 package (4,078 follow-up files differed). It now writes 0.999 only for schedule.
- **Z3:** pairs whose gcov run hit the 5 s timeout have an empty coverage side. They are marked `cov_empty` and are
  not valid (pairs 346 and 862).
- **CVC4:** `libcvc4` is a shared library in the artifact's Dockerfile, and the artifact runs `mull-runner` without
  `--ld-search-path`, so it sees only the 125 mutants of the CLI driver (none killed on valid pairs). Since 29/11/2026
  the package uses the population including `libcvc4.so` (21,181 mutants; sample of 2,000, seed 2026, 599 on covered
  lines): `large/cvc4_lib/` (`list_lib.py`, `run.sh`, `make_analysis.py`, kill stability `run_stab.sh`). On valid
  pairs 28 mutants are killed; 328 more fail only pairs that already fail on the original binary.

## Not covered yet

- No run on a clean machine; the mirror setup (step 1) is manual.
- The large-tier mutant runs take days per subject on 4-5 cores.
- The packages do not contain program outputs per side, so kills cannot be re-checked without rerunning.
