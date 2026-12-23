# Reproducing MTEval

How to check the released dataset and regenerate the results reported in the paper. Everything here runs from `code/`.
Last checked: 13/12/2026 (commands run against the published tcas and tot_info packages).

There are four levels. Each one needs only the levels above it:

| Level | What you reproduce | Needs | Time |
|:--|:--|:--|:--|
| 1. Framework | metrics and meta-metrics behave as documented | this repository | about 1 min |
| 2. Dataset | the packages you downloaded are complete, consistent and unmodified | the Zenodo packages (2.2 GB) | minutes per package |
| 3. Paper results | Tables V–X, Figure 5 and the cross-check tables of the report | level 2 data, a multi-core machine | about 15 min (tcas) to hours (all) |
| 4. Dataset rebuild | a package rebuilt from the subject's source equals the published one | Docker | about 25 min (tcas) |

## Fastest route: Docker

Two images, both pinned (base image digest, package versions):

| Image | Dockerfile | For |
|:--|:--|:--|
| analysis | [`code/Dockerfile`](../Dockerfile) | levels 1-3: Python 3.12 and the exact package versions of the paper run |
| factory (published as `ghcr.io/png261/mteval-dataset-builder:v1.0` and `ghcr.io/mteval-bench/mteval-dataset-builder:v1.0`) | [`code/factory/release_v1/Dockerfile`](../factory/release_v1/Dockerfile) | level 4: gcc 11.4, gcovr 6.0, clang 15.0.7, Mull 0.34.2 (the build will not succeed with other versions) |

```bash
# from code/
# levels 1-3, quick: CI checks; tcas and tot_info downloaded, validated, audited; tcas evaluation rerun and compared
docker build -t mteval -f Dockerfile .
docker run --rm -v mteval-data:/data mteval
docker run --rm -v mteval-data:/data mteval tools/repro/reproduce_all.sh --full    # all 11 subjects (hours)

# level 4: rebuild tcas from the SIR source and compare it cell by cell with the published package
IMAGE=ghcr.io/png261/mteval-dataset-builder:v1.0 bash factory/release_v1/sir/rebuild_check.sh tcas --smoke   # test (minutes)
IMAGE=ghcr.io/png261/mteval-dataset-builder:v1.0 bash factory/release_v1/sir/rebuild_check.sh tcas --full    # whole package
bash factory/release_v1/sir/rebuild_check.sh tcas                                                    # build the image yourself
```

Without Docker, `tools/repro/reproduce_all.sh [--quick|--full]` runs the same steps in your Python environment
(`pip install -r tools/repro/requirements-frozen.txt` gives the paper's versions). Each step is described below.

## 1. Framework

Python 3.10, 3.11 or 3.12.

```bash
git clone https://github.com/mteval-bench/mteval.git
cd mteval/code
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

pytest -q                                              # 350 passed on a fresh install (23/12/2026)
ruff check mteval tests tools experiments
mypy
python tools/docs/generate_registry_reference.py --check
```

These are the same four steps CI runs (`.github/workflows/tests.yml`). The exact package versions of the paper run
(`experiments/full_v1/results/pip_freeze.txt`) are pinned in `tools/repro/requirements-frozen.txt` (pip) and
`tools/repro/environment.yml` (conda).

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

The checks are in `mteval/dataset/schema_v1.py`; the schema is [`PACKAGE_SCHEMA_v1.md`](PACKAGE_SCHEMA_v1.md). The same
rules for single files are available as JSON Schemas in [`schema/v1/`](schema/v1/) for tools outside Python.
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
export MTEVAL_DATA_DIR=$HOME/mteval-data          # same directory as above
export MTEVAL_OUT_DIR=$PWD/experiments/outputs/rerun   # absolute; the default is the committed results, which this would overwrite
cd experiments/full_v1

python make_suites.py                             # suites: seeds 42, 1337, 2026; k = 25, 50, 100; 100 per setting
for s in tcas totinfo replace schedule schedule2 print_tokens print_tokens2 grep sqlite duckdb z3; do
  python score_metrics.py --subject "$s"          # resumable; subjects can run in parallel
done
python meta_eval.py                               # Table VII, pooled tau, size control, binary outcome
python summarize.py                               # $MTEVAL_OUT_DIR/SUMMARY.md
cd ../..                                          # back to code/
python tools/repro/compare_results.py "$MTEVAL_OUT_DIR"   # compare with the committed run (below)
```

Cost of the published run (16 cores): 17.3 CPU-hours of metric scoring, about 5.8 hours wall-clock with the
subjects in parallel; peak memory 3.2 GB (SQLite). Z3, DuckDB and SQLite take most of the time.

The committed results of that run are in `experiments/full_v1/results/` and `results_combo/`. Each has a
`provenance.txt` (commit and Python version) and a `pip_freeze.txt`. Suites are drawn with fixed seeds, so a rerun
should match them up to floating-point rounding.

### Tables of the paper from the committed results

This takes a few seconds and needs neither the data packages nor the mutants. Table numbers are those of the IEEE version.

```bash
(
  unset MTEVAL_OUT_DIR MTEVAL_SUBSET                         # read the committed results, not a rerun
  cd experiments/full_v1
  python paper_v3.py --paper ../../../paper/content            # Tables V, IX and X
  python seeded_fault_check.py --paper ../../../paper/content  # Table VIII
)
git diff ../paper/content                                    # empty: the tables equal the committed ones
```

`paper/` is in the course repository; without it, leave out `--paper` and compare the CSV files in
`results/meta_v3/`. Table V is `rq1_primary.csv`.

### Check a rerun against the paper

`tools/repro/compare_results.py OUT_DIR` joins your `OUT_DIR/meta/tau_all.csv` with the committed one on (subject, seed,
k, m, ground truth, metric) and reports, per subject, rows that are missing, rows the paper run does not have, and
rows whose tau or partial tau differs (tolerance 1e-9). `reproduce_all.sh` runs it at the end. On 13/12/2026 a tcas
rerun matched all 6,480 committed rows exactly.

### Cross-check analysis (Section 6.6 of the term-paper report)

Up to mid-December 2026 its tables were Tables V and VIII of the paper. They are now only in the report. The paper still
uses the Mantel–Haenszel odds ratio (Section VI-A) and the random MR shares (Table IX).

This second analysis (Dirichlet MR shares, Δτ against `C_line` pooled with Hartung–Knapp CIs, MDE, Mantel–Haenszel
odds ratio, meta-regression on system characteristics) is in `experiments/*tv2*.py`; its committed results are in
`experiments/tv2_v5/results/` (see its [README](../experiments/tv2_v5/README.md) for every command and file).
```bash
python experiments/tv2_v5/check_tables.py          # seconds: recomputes the pooled Δτ against C_line, MDE, pooled OR and meta-regression from the committed per-system CSVs
python experiments/run_tv2_meta_eval.py --subjects tcas --out /tmp/tcas   # about 6 minutes: matches the tcas rows of results/meta.csv
```
On 15/12/2026 the tcas rerun matched all 704 committed rows and all 140,800 per-suite scores exactly. The per-suite file
(`suites.csv.gz`, 19 MB) is not committed; `run_tv2_meta_eval.py` regenerates it with fixed seeds.

### Defect4MR controls

The validity controls on the Defect4MR real-defect data (`experiments/outputs/dataset_controls.md`):

```bash
python experiments/run_dataset_controls.py --tarball defect4mr_scientific.tar.gz --seed 0
```

## 4. Dataset rebuild

`factory/release_v1/sir/rebuild_check.sh [SUBJECT] [--smoke|--full]` rebuilds a package inside the factory image. The subject is chosen on the command line; at present only `tcas`, the fastest package, is scripted. `--smoke` is a test of a few minutes (coverage and kills on the first 200 pairs); `--full` rebuilds everything. With `IMAGE=ghcr.io/png261/mteval-dataset-builder:v1.0` the published image is pulled instead of built.

The full run rebuilds tcas from the SIR source
(SHA-256 checked) and compares the result with the published package: the 4,089 pairs, their validity, the coverage of
every side, the 87 Mull mutants with every kill, crash and timeout, and the 41 seeded faults. Result on 13/12/2026:
identical, except the `crashes` list of one mutant whose outcome is undefined behaviour and depends on the machine (explained there). See [`factory/release_v1/README.md`](../factory/release_v1/README.md) ("Rebuild check").

## Metadata for citation and discovery

* [`release_v1/CITATION.cff`](release_v1/CITATION.cff): how to cite the dataset (authors, DOI, licence as on Zenodo).
* [`release_v1/croissant.json`](release_v1/croissant.json): Croissant 1.0 metadata (MLCommons) of the 11 archives, with
  record sets for the pairs and mutants of each package; regenerate with `tools/publish/make_croissant.py`, check
  with `mlcroissant validate --jsonld docs/release_v1/croissant.json`.
* [`release_v1/DATASHEET.md`](release_v1/DATASHEET.md): datasheet (Gebru et al.).

## Known gaps

* Only tcas has a scripted rebuild check. The other SIR programs and grep use the same image and scripts
  (`sir_gen.py`, `sir_pipeline.py`) but have not been rebuilt outside the build server; the large tier (SQLite,
  DuckDB, Z3) needs the mc-validity kit and days of mutant runs per subject.
* Packages store no program outputs, so a kill cannot be re-checked without rerunning the mutant.
* The rebuild check ran on linux/arm64; the release was built on linux/amd64 (both supported by the factory image).
