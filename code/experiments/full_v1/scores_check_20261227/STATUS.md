# full_v1 raw score files: status on 27/12/2026

**Status: found and complete (99/99), but not final.** The advisor's V1.1 check has not been run yet, and the Z3 files hold the ground truth from before the fix of 20/12/2026. Do not cite the Z3 ground-truth columns from here.

`scores/` is an unchanged copy of the folder found on the experiment server. Nothing was re-run or edited, and the Zenodo data was not touched.

## Which run this is

| Item | Value |
|---|---|
| Source on the server | `~/mteval_2/code/experiments/full_v1/results/scores` |
| Commit recorded in the run's `provenance.txt` | `5aa7b31`, with uncommitted changes (listed in `../results/provenance.txt`) |
| Date of the Z3 primary files | 18/12/2026 11:56, the end time of Z3 in `../results/SUMMARY.md`, section 4 |
| Match with the published `../results/scores_main_k100.csv.gz` (k = 100) | the ten systems other than Z3: every published column is equal; Z3: only the four ground-truth columns differ |

Two older complete copies (Z3 files of 07/12/2026) are on the server under `~/mteval_1`; they are not used here. The scores of the clean rerun of 20/12/2026 (commit `d3ff6a9`), the source of the Z3 values in the paper, were not found in the folders searched (`~/mteval_1`, `~/mteval_2`).

## Task 1: finding the folder

| Output asked for | Answer |
|---|---|
| Machine | the team's experiment server (16 CPUs, `../results/provenance.txt`); the absolute path is given to the team directly, because it contains an account name |
| Relative path of the run | `code/experiments/full_v1/results/scores`, in the copy `~/mteval_2` |
| Commit | `5aa7b31`, with uncommitted changes |
| Configuration | seeds 42, 1337, 2026; k = 25, 50, 100; 100 suites per file; m = 1 to M_s |
| Primary files found | 99/99 |
| Missing files | none |
| `MTEVAL_OUT_DIR` | not set in the shell that ran the check |

| System | M_s | Primary files (m = M_s) | Files for every m |
|---|---|---|---|
| duckdb, grep, sqlite | 6 | 9/9 each | 54 each |
| print_tokens, print_tokens2, replace, schedule, schedule2, tcas, totinfo, z3 | 3 | 9/9 each | 27 each |
| **Total** | | **99/99** | **378** |

Excluded, as instructed: `results_combo`, `results_combo_smoke` and `results_smoke`. No unfinished `.tmp` files were found. The count follows the naming rule above; the comparison with `expected_files.csv` is still to do, because that file comes with the V1.1 package.

## Checks done

The 99 primary files are 11 systems x k {25, 50, 100} x seed {42, 1337, 2026} at m = M_s (6 for duckdb, grep, sqlite; 3 for the others). Results per file: `check_99_files.csv`.

| Check | Result |
|---|---|
| Primary files present and readable to the end | 99/99 |
| Score files for every m | 378/378 |
| 100 suites per primary file, `suite_id` 0 to 99 once each | 99/99 |
| `subject`, `seed`, `k`, `m` match the path | 99/99 |
| Columns `MTcov`, `MTcov_suite`, `MC_line` present | 99/99 |
| `MTcov`, `C_branch`, `MS_mt_rel_strict`, `MS_mt_min` finite and in [0, 1] | 99/99 |
| Files where one of those four columns is constant | none |
| `MTcov` equal to `MTcov_suite` in every suite | 99/99, as expected at m = M_s, where every MR is in the suite |

## Open points

- [ ] Run the advisor's V1.1 tool, compare with its `expected_files.csv`, and cross-check on a second machine.
- [ ] Find the scores of the 20/12/2026 clean rerun and decide which copy goes to the advisor. Do not mix the two.
- [ ] `MTcov` is marked provisional in the code (`code/docs/REGISTRY.md`): its definition has not been verified against Liu et al. (2024).
- [ ] Fill in the V1.1 `provenance.txt`, then package with the V1.1 tool.

## Cross-check (28/12/2026)

Done on a separate copy with an independent script, not the V1.1 tool: 99/99 files, 9,900 rows, no file-level issue; 360/396 tau_b values equal the published ones, the 36 that differ are all Z3. See `crosscheck_QuangAnh/README.md`.

Update: the corrected Z3 files (m = 3) are now in `z3_scores_96/`. With them all 396 tau_b values equal the published ones. This answers the open point on the Z3 scores of 20/12/2026 for m = 3 only.

**V1.1 tool package: not obtained yet (28/12/2026).** It is a separate package from the advisor (`START.cmd`, `expected_files.csv`), not the code release: the `v1.1` and `v1.1.1` releases of mteval-bench/mteval have no attached files and the `v1.1.1` tree has neither file.

MR lists (28/12/2026): the `mrs` column of all 387 score files matches `mr_spec.json` and `pairs.json` of the 11 Zenodo packages, and the package SHA-256 values equal the catalog (`crosscheck_QuangAnh/mr_check.csv`).

## Contents

- `scores/`: 778 files (378 `*.csv.gz`, 378 `*.faults.npz`, and `columns.json` and `timing.json` for each system)
- `manifest.sha256`: SHA-256 of every file, computed on the server. Check from this folder with `sha256sum -c manifest.sha256`.
- `check_99_files.csv`: one row per primary file
