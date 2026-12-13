# Reproducing MTEval

How to check the released dataset and regenerate the results reported in the paper. Everything here runs from `code/`.
Last checked: 13/12/2026 (commands run against the published tcas and tot_info packages).

There are three levels. Each one needs only the level above it:

| Level | What you reproduce | Needs | Time |
|:--|:--|:--|:--|
| 1. Framework | metrics and meta-metrics behave as documented | this repository | about 1 min |
| 2. Dataset | the packages you downloaded are complete, consistent and unmodified | the Zenodo packages (2.2 GB) | minutes per package |
| 3. Paper results | Table IV, Figure 2 and the other evaluation tables | level 2 data, a multi-core machine | hours (see below) |

Rebuilding the packages themselves from the subject programs (running coverage and mutants again) is a separate
procedure on the build server: see [`factory/release_v1/README.md`](../factory/release_v1/README.md). It has not yet
been run on a clean machine.

## 1. Framework

Python 3.10, 3.11 or 3.12.

```bash
git clone https://github.com/mteval-bench/mteval.git
cd mteval/code
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

pytest -q                                              # 321 tests at the time of writing
ruff check mteval tests tools experiments
mypy
python tools/docs/generate_registry_reference.py --check
```

These are the same four steps CI runs (`.github/workflows/tests.yml`). Exact package versions of the paper runs are in
`experiments/full_v1/results/pip_freeze.txt`.

## 2. Dataset

### Download

The v1 release is Zenodo record 24424157 (DOI 10.5281/zenodo.24424157): 11 packages, one per subject.
`MTEVAL_DATA_DIR` sets where packages are stored (default `~/.cache/mteval`); packages go to `$MTEVAL_DATA_DIR/subjects/<id>`.

```bash
export MTEVAL_DATA_DIR=$HOME/mteval-data
for s in tcas totinfo replace schedule schedule2 print_tokens print_tokens2 grep sqlite duckdb z3; do
  mteval dataset download "$s"
done
mteval dataset list
```

Download each subject by name as above. `--all` and `--tier` also try catalog entries that are not in the v1 release
(marked "Planned" by `mteval dataset list`). The download checks each tarball's MD5 against the Zenodo record.

| Package | Size | Package | Size |
|:--|--:|:--|--:|
| tcas | 0.8 MB | print_tokens2 | 6.0 MB |
| totinfo | 1.4 MB | grep | 23 MB |
| replace | 3.8 MB | sqlite | 761 MB |
| schedule | 4.9 MB | duckdb | 754 MB |
| schedule2 | 5.4 MB | z3 | 595 MB |
| print_tokens | 5.2 MB | **total** | **2.2 GB** |

SIR programs, their test inputs and the grep input files are not redistributed. Each package's `fetch_inputs.sh`
downloads them and checks their SHA-256; you only need them to rerun the programs, not for levels 2 and 3.

### Validate: does the package follow the schema?

```bash
mteval dataset validate tcas --verify-hashes
```

For packages that declare `schema_version: "mteval-package/1"` (all v1 packages), this checks, in addition to the
layout and `MANIFEST.sha256`:

* required files and `subject_meta.json` fields; `counts` agree with the data;
* pair ids are 0..n-1, every side uses the Input encoding `{argv, stdin, file}`, MR ids match `mr_spec.json`;
* `clean.json` gives a known status for every pair;
* every kill, crash and timeout, of mutants and of seeded faults, lies on a valid pair, and the control build
  `faults/orig.json` kills nothing;
* every valid pair has coverage arrays, and every index lies inside the element universe;
* every row of `expected_metrics.json` (coverage, MC and mutation score per MR and original suite) is recomputed
  from the package and matches. `--skip-expected` skips this step, which is the slowest one on the large packages.

The checks are in `mteval/dataset/schema_v1.py`; the schema is [`PACKAGE_SCHEMA_v1.md`](PACKAGE_SCHEMA_v1.md).
Expected output on a released package:

```
[*] Validating 'tcas' against MTEval Common Template...
[✓] Subject 'tcas' has the required MTEval package layout.
```

### Audit: how much can the ground truth be trusted?

```bash
mteval dataset audit tcas --json tcas_audit.json
```

The audit reports hard errors and measured warnings, such as kills that depend on crashes, mutants no pair reaches,
or pairs whose two sides cover the same lines. Warnings are not failures: they are properties to report with any
result built on the package. Thresholds and the meaning of each check are in [`QUALITY_GATE.md`](QUALITY_GATE.md).

## 3. Paper results

The evaluation of Sections IV and V is in `experiments/full_v1/`; its [README](../experiments/full_v1/README.md)
lists every command and output file. In short:

```bash
cd experiments/full_v1
export MTEVAL_DATA_DIR=$HOME/mteval-data          # same directory as above

python make_suites.py                             # suites: seeds 42, 1337, 2026; k = 25, 50, 100; 100 per setting
for s in tcas totinfo replace schedule schedule2 print_tokens print_tokens2 grep sqlite duckdb z3; do
  python score_metrics.py --subject "$s"          # resumable; subjects can run in parallel
done
python meta_eval.py                               # Table IV, pooled tau, size control, binary outcome
python summarize.py                               # results/SUMMARY.md
```

Cost of the published run (16 cores): 17.3 CPU-hours of metric scoring, about 5.8 hours wall-clock with the
subjects in parallel; peak memory 3.2 GB (SQLite). Z3, DuckDB and SQLite take most of the time.

The committed results of that run are in `experiments/full_v1/results/` and `results_combo/`. Each has a
`provenance.txt` (commit and Python version) and a `pip_freeze.txt`. To check a rerun, compare your
`results/meta/table4_rq1.csv` with the committed one. Suites are drawn with fixed seeds, so the values should match
up to floating-point rounding.

### Defect4MR controls

The validity controls on the Defect4MR real-defect data (`experiments/outputs/dataset_controls.md`):

```bash
python experiments/run_dataset_controls.py --tarball defect4mr_scientific.tar.gz --seed 0
```

## Known gaps

* The build-server scripts (`factory/`) have not been run on a clean machine, so the packages can be checked
  (level 2) but not yet rebuilt by an outside party.
* Packages store no program outputs, so a kill cannot be re-checked without rerunning the mutant.
* `tools/repro/environment.yml` pins `numpy<2`, while the paper runs used numpy 2.5.5 (see `pip_freeze.txt`).
