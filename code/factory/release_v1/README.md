# MTEval v1: scripts that produced the release data

These are the scripts that produced the MTEval v1 preview packages (Zenodo draft 24424157). They were copied unchanged
from the build server on 27/11/2026. The scripts expect the server layout described below (`$HOME/sir_build`,
`$HOME/sir_mirror`, `$HOME/mc-validity`). `Dockerfile` rebuilds the toolchain of `dc_sqlite` without the server, and
`sir/rebuild_check.sh` uses it to rebuild tcas on a clean machine (see "Rebuild check").

## Pinned inputs

| Input | Version |
|---|---|
| Ba et al. artifact (Metamorphic Coverage, ISSTA 2026) | github.com/nus-test/metamorphic_coverage @ 5d52863 |
| Large-tier pipeline (kit build, mutant runner, analysis) | github.com/png261/mc-validity @ 52e6642 (branch rq2/main) |
| Docker image `dc_sqlite`, used for every SIR run | built by `./mc kit build sqlite` in mc-validity @ 52e6642; image ID `sha256:113fd8ddc673abf59ec34b93f63c9cb8fe48612aae598f9b60b0c777f2e29175` (gcc 11.4, gcovr 6.0, clang-15, Mull 0.34.2) |
| SIR Siemens programs (v2.0, replace v2.1) | github.com/xuexuehan/Siemens-suite @ 4c5c26a; SHA-256 of each tarball in `sir/SIR_MIRROR_SHA256SUMS` |
| SIR grep (v5, GNU grep 2.4.2) | github.com/psuplus/CtChecker @ b4bcaea, `ResearchTests/SIR/grep` |

## Factory image (`Dockerfile`)

`dc_sqlite` is the artifact's `Code/mc/targets/sqlite/sqlite.dockerfile` (metamorphic_coverage @ 5d52863) with the
Mull apt repository replaced by the GitHub release deb (mc-validity @ 52e6642, `common/code/kit/build_images.sh`).
`Dockerfile` keeps what the SIR runs use and pins it:

| Part | `dc_sqlite` | `Dockerfile` |
|---|---|---|
| base | `ubuntu:22.04` (tag) | `ubuntu:22.04@sha256:b000e69a…` (digest) |
| compilers | apt gcc (build-essential), clang-15, llvm-15 | same; the build fails unless gcc 11.4 and clang 15.0.7 |
| gcovr | `pip install gcovr==6.0` | same |
| Mull | `Mull-15-0.34.2-LLVM-15.0.7-ubuntu-amd64-22.04.deb` | same deb, SHA-256 checked; the aarch64 deb on arm64 |
| dropped | tclsh, crudini, vim, the SQLite sources | not used by `sir/` |
| added | | numpy 1.26.4 (`release/compare_rebuild.py`), the `sir/` and `release/` scripts in `/opt/factory` |

The versions found are written to `/etc/mteval-toolchain.txt` in the image.

The built image is published, so the rebuild does not need a local build. Its name says what it is for: it builds
(rebuilds) the dataset packages of the small and medium tier. Until 23/12/2026 it was called `mteval-factory`; the packages
with that name were removed on 23/12/2026, so only `mteval-dataset-builder` exists (same digest).

| Registry | Image | Note |
|---|---|---|
| official repository | `ghcr.io/mteval-bench/mteval-dataset-builder:v1.0` | digest `sha256:ae33fa33f19b90555b174e20ebba6f3d2a8cc67a093c96d0350eeccc4ce43924` (linux/amd64 and linux/arm64), pushed 17/12/2026 |
| development repository | `ghcr.io/png261/mteval-dataset-builder:v1.0` | the same image, copied by digest by the workflow `.github/workflows/factory-image.yml` |

## Rebuild check

```bash
# from the repository root; needs Docker only
IMAGE=ghcr.io/png261/mteval-dataset-builder:v1.0 bash code/factory/release_v1/sir/rebuild_check.sh tcas --smoke   # test, a few minutes
IMAGE=ghcr.io/png261/mteval-dataset-builder:v1.0 bash code/factory/release_v1/sir/rebuild_check.sh tcas --full    # whole package, about 25 min
bash code/factory/release_v1/sir/rebuild_check.sh tcas                                                    # build the image locally first
```

| Choice | Values |
|---|---|
| package | `tcas` (the fastest package, and the only one with a scripted rebuild; see "Not covered yet") |
| `--smoke` | test that the image and the pipeline work: all 4,089 pairs, their validity and the 87 mutants are rebuilt and compared; coverage and kills are compared on the first 200 pairs (`SMOKE_PAIRS`); the seeded faults are skipped |
| `--full` (default) | everything, as described below |
| `IMAGE` | pull this image instead of building `Dockerfile`; `PLATFORM=linux/amd64` selects the release platform |

The scripts of the checkout (`sir/`, `release/`) are mounted over the copies inside the image, so the image only provides
the toolchain. The same check runs on GitHub Actions (`factory-image` workflow: on every change of this folder as a smoke
test, or by hand with the mode `full`).

Changes to the scripts for the smoke test (23/12/2026; they do not change a full run or any package):
`sir_tcas_pipeline.py` reads `SMOKE_PAIRS` in its `cov` phase, and `compare_rebuild.py` takes `--smoke`.

`sir/rebuild_check.sh` rebuilds tcas from the SIR tarball in a fresh container and compares it, cell by cell, with the
published `mteval_tcas_v1.tar.gz` (`release/compare_rebuild.py`): pairs, validity, the coverage of all 8,164 sides
(lines, line counts, branches, functions), the 87 Mull mutants with every kill, crash and timeout, and the 41 seeded
faults plus the `orig` control.

| Run (13/12/2026) | Result |
|---|---|
| linux/arm64 (Apple M-series, Docker 29.5) | identical except 1 cell (below) |
| linux/amd64 (emulated on the same Mac, about 4 h) | identical except the same 1 cell (below) |
| 23/12/2026, linux/amd64 native (GitHub Actions runner, published image, `--full`, 37 min) | identical in every cell, that one included: 8,164 coverage sides, 9,316 kill, crash and timeout cells, 42 fault versions |
| 23/12/2026, same runner, `--smoke` (about 1.5 min) | identical: 400 coverage sides, 300 cells |

The one difference: mutant `cxx_remove_void_call` at tcas.c:172 removes `exit(0)` at the end of `main`. The package
records a crash on all 4,082 valid pairs; the rebuild exits with status 1 and no signal on both platforms (amd64 as well, so this is not an arm64 effect). The
disassembly shows why this is machine-dependent: Mull compiles each mutant as its own copy of `main`, and without the
`exit` call the mutated copy runs off its end into the next copy in the binary (the mutant at line 150). That copy
reads `argc`/`argv` from whatever is left in the argument registers after `fprintf`: below 13 it prints the usage and
exits 1 (our runs); otherwise it dereferences a junk `argv` and gets SIGSEGV (consistent with the build server). The
leftover values depend on the CPU-specific code glibc selects. Both sides behave alike, so the mutant is not killed
either way; only its `crashes` list (and the subject's `crashed` counts in `expected_metrics.json`) depends on the
machine. `compare_rebuild.py` excuses this one mutant by id and fails on any other difference.

**Pair generation seed.** The released tcas pairs are reproduced by `gen_tcas_xie.py` with its default seed
**20261123** (all 4,089 pairs identical); with 20261124 only 2,660 are. The tcas package's `subject_meta.json` records
`runtime.pair_generation_seed: 20261124`, copied from the SIR default in `to_schema_v1.py`; that is wrong for tcas.
`to_schema_v1.py` now writes 20261123 for tcas; the published v1.0 package keeps the old value until the next release.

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
| `rerun_sir_cells.py SIR_PIPELINE.py DIR OUT_DIR` | reruns the stored crash and timeout cells with `OUT_CAP` 16 MB and `T_SIDE=2`, keeps each side's status and return code (−25 = output cap). Does not change the packages |
| `stab_sir_pairs.py SIR_PIPELINE.py DIR OUT.json [N] [R]` | runs N valid pairs (default 200, seed 2026) R times (default 5) on the original program and lists the pairs whose output, side status or MR verdict changes |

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

Reruns of stored cells (14/12/2026; they read the published packages and do not change them):
`rerun_tasks.py PKG_DIR SUBJ OUT` writes the task lists (d1: DuckDB crash cells on valid pairs; d5: 500 strict
kill cells × 3; d15: 500 valid pairs × 5 on the original program), `rerun_cells.py MULL_CODE KIT TASKS OUT` runs
them inside `dc_<subject>` (fork server for SQLite only, as in the original run; DuckDB needs 6 CPUs, because its
results depend on the thread count), and `rerun_summary.py RES_DIR KIT_ROOT` writes the rates with Wilson 95% CIs.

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

- Only tcas has a scripted clean-machine rebuild (`sir/rebuild_check.sh`). For the other SIR programs the mirror
  setup (step 1) is manual and the scripts expect the server layout; they run in the same image.
- The large-tier mutant runs take days per subject on 4-5 cores.
- The packages do not contain program outputs per side, so kills cannot be re-checked without rerunning.
