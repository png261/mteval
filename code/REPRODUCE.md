# REPRODUCE — MTEval

How to run a small example, recompute the paper's numbers from the stored files, and rerun the whole experiment. Required by the IT5440 course notice (2.4).
Install first (see [INSTALL.md](INSTALL.md)); run every command from `code/`.
The full guide, with the four reproduction levels and the Docker route, is [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md).

## 1. Small example (about 15 minutes)

Download one subject, check it, and evaluate it on its own:

```bash
mteval dataset download tcas
mteval dataset validate tcas --verify-hashes      # checks SHA-256
mteval dataset audit tcas
mteval evaluate --subject tcas --metric MC_line --suite-size 100
```

## 2. Recompute the paper's tables from the stored results (seconds)

Needs neither the data packages nor the mutants: it reads the committed `results/` files. Table numbers are those of the IEEE paper.

```bash
( unset MTEVAL_OUT_DIR MTEVAL_SUBSET
  cd experiments/full_v1
  python paper_v3.py --paper ../../../paper/content           # Tables V, IX, X and Figure 5
  python seeded_fault_check.py --paper ../../../paper/content  # Table VIII
)
python experiments/tv2_v5/check_tables.py                      # cross-check tables (report 6.6), MDE, pooled OR
( unset MTEVAL_OUT_DIR MTEVAL_SUBSET
  cd experiments/full_v1
  python per_system_test.py --out /tmp/per_system_test.csv     # the 9 of 36 tests within single systems (B = 10,000; a few minutes)
  python pooling_m1.py                                         # RQ2, pooling of MR combinations
  python review3_checks.py                                     # branch-coverage tau_b, Holm for RQ2, SIR as one unit, MS spread
)
```

The last three commands read two committed extracts of the per-suite scores, `results/scores_main_k100.csv.gz` (11 × 300 suites,
k = 100, m = M_s) and `results_combo/scores_pooling_m1.csv.gz` (150 suites per MR, m = 1), so they need no data package. The extracts
were regenerated on 23/12/2026 from the Zenodo packages (`pack_scores.py`) and reproduce the committed τ_b values exactly.
`per_system_test.csv` comes back with the same Δτ, CI and p; four Holm-adjusted p-values differ in the sixth digit.
The other files of `results_combo/` are those of the original run and have not been regenerated from a clean checkout.

`git diff ../paper/content` should be empty: the generated tables equal the committed ones.
`paper_v3.py` also rewrites seven files of `experiments/full_v1/results/meta_v3/`. With other library versions than the published run
they differ in the last digits only (largest difference 1.6e-15 on 23/12/2026, Python 3.15); restore them with
`git checkout experiments/full_v1/results/meta_v3`.

Sections 1 and 2 and the install steps were run as written, in a fresh clone with a new virtual environment, on 23/12/2026 (macOS, arm64): every command ended without error.

## 3. Rerun the whole experiment (hours)

Set an output directory so the committed results are not overwritten, then follow the main run in [`experiments/full_v1/README.md`](experiments/full_v1/README.md):

```bash
export MTEVAL_DATA_DIR=$HOME/mteval-data     # the 11 Zenodo packages (2.2 GB)
export MTEVAL_OUT_DIR=$PWD/experiments/outputs/rerun
cd experiments/full_v1
python make_suites.py
for s in tcas totinfo replace schedule schedule2 print_tokens print_tokens2 grep sqlite duckdb z3; do
  python score_metrics.py --subject "$s"     # resumable; subjects can run in parallel
done
python meta_eval.py && python summarize.py
cd ../.. && python tools/repro/compare_results.py "$MTEVAL_OUT_DIR"   # compare with the committed run
```

On 23/12/2026 these commands were run for tcas alone in a fresh clone (`--subjects tcas` for `make_suites.py`, `meta_eval.py` and
`compare_results.py`; about 15 minutes): 6,480 committed rows, 0 missing, 0 differing.

The published run took about 5.8 hours wall-clock on 16 cores. Suites use fixed seeds (42, 1337, 2026), so a rerun matches the committed values up to floating-point rounding.

## 4. Rebuild a dataset package from source (Docker)

The factory image holds the toolchain of the small and medium tier (gcc 11.4, gcovr 6.0, clang 15.0.7, Mull 0.34.2). It is published
as `ghcr.io/png261/mteval-dataset-builder:v1.0` (the same image as `ghcr.io/mteval-bench/mteval-dataset-builder:v1.0`), so only Docker is needed.

```bash
# from code/
IMAGE=ghcr.io/png261/mteval-dataset-builder:v1.0 bash factory/release_v1/sir/rebuild_check.sh tcas --smoke   # test that it works (about 2 min)
IMAGE=ghcr.io/png261/mteval-dataset-builder:v1.0 bash factory/release_v1/sir/rebuild_check.sh tcas --full    # whole package (25 to 40 min)
```

Both commands were run as written on 23/12/2026 by the `factory-image` workflow (GitHub Actions, linux/amd64): the smoke test and the
full rebuild were identical to the published package in every cell.

The script downloads the SIR source and the published package, rebuilds the package in a container and compares the two cell by cell;
it exits 0 only if they match. The first argument chooses the package: at present only `tcas`, the fastest one, is scripted.
The other SIR programs and grep use the same image and scripts but need manual steps, and the large tier needs days of mutant runs
([`factory/release_v1/README.md`](factory/release_v1/README.md)).
