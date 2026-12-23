# INSTALL — MTEval

Setup, library versions and install steps. Required by the IT5440 course notice (2.4).
Run every command from `code/`.

## Requirements

- Python 3.10, 3.11 or 3.12 (the versions CI tests). The published results were produced with Python 3.12.13 and the clean re-run with Python 3.13.9 (see `experiments/full_v1/results/provenance.txt` and `provenance_clean_rerun.txt`).
- Linux (Ubuntu 20.04+) or macOS 12+ (Apple Silicon or Intel)
- Git; C/C++ build tools only for the optional dataset rebuild

Pinned library versions are in [`pyproject.toml`](pyproject.toml) (runtime: `numpy>=1.24`, `scipy>=1.10`, …) and, exactly as used for the published results, in [`tools/repro/requirements-frozen.txt`](tools/repro/requirements-frozen.txt).

## Install

```bash
cd code
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Check the install on another machine

The course notice asks each group to test the install on a second machine before submitting. These two commands confirm it:

```bash
pytest -q                        # 350 passed on a fresh install (23/12/2026)
mteval dataset list              # prints the 11 subjects from the catalog
```

If both work, the environment is ready. To reproduce the paper's results from here, see [REPRODUCE.md](REPRODUCE.md). The longer setup notes (Docker image, native build) are in [`README.md`](README.md) and [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md).
