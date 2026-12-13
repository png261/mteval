# Artifact evaluation guide

For reviewers of the MTEval paper. The full procedure, with every command, is in
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md); this page is the short path and what each step shows.

| | |
|:--|:--|
| Code | https://github.com/mteval-bench/mteval (this repository, `code/`) |
| Dataset | Zenodo, DOI [10.5281/zenodo.24424157](https://doi.org/10.5281/zenodo.24424157) (v1.0, CC-BY-4.0, 11 packages, 2.2 GB) |
| Cite | [`release_v1/CITATION.cff`](release_v1/CITATION.cff); metadata: [`release_v1/croissant.json`](release_v1/croissant.json) (Croissant 1.0) |
| Needs | Docker (or Python 3.12), about 10 GB disk; any OS that runs Linux containers (amd64 or arm64) |

## Claims and how to check them

| Claim | Check | Time (6 cores) |
|:--|:--|:--|
| The framework's metrics and meta-metrics behave as documented | step 1 below (unit tests, lint, types, registry) | 1 min |
| The published packages are complete, internally consistent and unmodified | step 2 (`mteval dataset validate`, `audit`) | minutes per package |
| The paper's correlations follow from the packages | step 3 (rerun and compare with the committed `tau_all.csv`) | about 15 min for tcas; hours for all |
| A package follows from its subject program | step 4 (rebuild tcas in the factory image) | about 25 min |

## Quick path (Docker)

```bash
git clone https://github.com/mteval-bench/mteval.git && cd mteval
docker build -t mteval -f code/Dockerfile code
docker run --rm -v mteval-data:/data mteval                       # steps 1-3 on tcas (+ tot_info for step 2)
bash code/factory/release_v1/sir/rebuild_check.sh                 # step 4
```

The first command prints, per step, what it ran and ends with
`Done: every check passed and every recomputed value matches the paper run` (exit 0). Any difference stops it with
a non-zero exit. `... mteval tools/repro/reproduce_all.sh --full` does steps 1-3 for all 11 subjects.

## What we checked ourselves (13/12/2026)

* Step 3 on tcas: all 6,480 committed tau and partial-tau values reproduced exactly (max |diff| 0).
* Step 4 on tcas: pairs, validity, coverage of 8,164 sides, 87 mutants with all kills, crashes and timeouts, and 41
  seeded faults identical to the published package (except the crash list of one mutant with machine-dependent undefined behaviour, see
  [`factory/release_v1/README.md`](../factory/release_v1/README.md), "Rebuild check").

## Limits

* Only tcas has a scripted rebuild. Rebuilding the large tier (SQLite, DuckDB, Z3) takes days of mutant runs per
  subject and the mc-validity kit; we do not ask reviewers to do it.
* Packages store no program outputs, so a recorded kill is checked by rerunning the mutant (step 4), not by reading.
* These checks were run by the authors, not by an independent party.
