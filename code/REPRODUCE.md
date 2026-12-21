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
```

`git diff ../paper/content` should be empty: the generated tables equal the committed ones.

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

The published run took about 5.8 hours wall-clock on 16 cores. Suites use fixed seeds (42, 1337, 2026), so a rerun matches the committed values up to floating-point rounding.
