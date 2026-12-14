# Datasheet: MTEval v1

Follows "Datasheets for Datasets" (Gebru et al., CACM 64(12), 2021). Package format: `docs/PACKAGE_SCHEMA_v1.md`.

## Motivation

* **Purpose.** To evaluate adequacy measures for metamorphic testing (MT), such as line coverage or metamorphic
  coverage (MC), against fault detection measured by running the programs. Every number in the dataset comes from
  running the programs; nothing is synthesized.
* **Gap it fills.** Studies of MT adequacy rarely publish their test pairs, per-pair coverage and kill matrices
  together, so their results cannot be recomputed or compared.
* **Who.** Group 1 of the MTEval project (HUST); built on the artifact of Ba et al. (ISSTA 2026), the SIR Siemens
  programs and the MRs of Xie et al. (IST 2013) and Cao et al. (QSIC 2013).

## Composition

* **Instances.** One package per subject program. Each package holds metamorphic test pairs (source and follow-up
  input), their validity on the original program, per-side coverage (lines with hit counts, branches, functions),
  and the ground truth: which pairs kill which mutants; for the SIR programs also seeded faults; for SQLite also
  real bugs.
* **Subjects.** Large tier: SQLite, DuckDB, Z3 (TLP and NoREC; YinYang and SAE). Medium tier: grep. CVC4 was withdrawn
  on 06/12/2026 (mutants only in the command-line driver, no kills on valid pairs); TVM is not in the deposit.
  Small tier: tcas, tot_info, replace, schedule, schedule2, print_tokens, print_tokens2.
* **Counts.** In each package's `subject_meta.json` (`counts`) and README.
* **Sampling.** Every subject has the whole Mull population (SQLite less 33 and DuckDB less 35 excluded mutants, listed
  in `population.json`; mutants no pair executes are not run and are not killed). Pairs form 10 original suites of 100 per MR where
  the MR has enough valid pairs.
* **Missing or excluded.** Pairs that violate their MR on the original program, are nondeterministic, or have an
  empty coverage side are kept but marked invalid in `clean.json`; ground truth uses valid pairs only. Program
  outputs are not included.
* **Not redistributed.** SIR programs, SIR inputs and the grep inputs: `fetch_inputs.sh` downloads them and checks
  SHA-256. SQLite source (public domain) is included.
* **Sensitive data.** None.

## Collection process

* **Test pools.** SQLite, DuckDB: SQLancer as in Ba et al.'s README (one generated database per pool, no fixed seed).
  Z3, CVC4: YinYang and smtfuzz as in the README (their pools are not published, so ours are regenerated). SIR
  programs: the SIR test universe as source tests, follow-ups by our generators (seed 20261124).
* **Coverage.** gcc 11.4 `--coverage`, gcovr 6.0, inside the artifact's Docker images (digests in `subject_meta.json`).
* **Mutants.** Mull 0.34.2 (LLVM 15); a mutant is run only on the pairs that reach its line, the others behave as on
  the original. A pair kills a mutant when its MR relation is violated on the mutant.
* **Checks.** Harness verdicts against the artifact (kit verify), SIR fault matrices (99.85-100 %), Table 4 of Ba et
  al. (line, MC, MS per MR), audits of every package, MANIFEST checksums.
* **Period.** 16-27 November 2026.

## Preprocessing

Validity filter (`clean.json`), kills restricted to valid pairs, `cov_empty` marking (Z3), conversion to the package
schema (`to_schema_v1.py`). The raw outputs of the runs stay on the build server.

## Known biases and limits

* One random SQLancer database per DBMS pool: coverage depends on that database (DuckDB line coverage is 3-4.5 points
  above Ba et al.).
* SMT pools are regenerated; MC (Z3, CVC4) and Z3 mutation score differ from Ba et al.
* SAE pairs mostly violate their relation on the original solver: use them for coverage and MC only.
* No equivalent-mutant filter yet.
* schedule MR1 and MR2 use ratio 0.999 instead of 1.00 (see the package README).
* Every deviation is listed in `subject_meta.json` (`deviations`) of its package.

## Uses

* **Intended.** Comparing adequacy measures for MT; studying MR effectiveness; fault localization with MT.
* **Not intended.** Claims about other kinds of systems, or about real-bug detection beyond the SQLite bugs and SIR
  seeded faults included.

## Distribution and maintenance

* Zenodo, one DOI per release; package versions and changes in `CHANGELOG.md`.
* Reader: the `mteval` package (reads `mteval-package/1`). Build scripts: `code/factory/release_v1` of the repository.
* Problems: open an issue in the MTEval repository.
* **Licences.** The data we produced (pairs, coverage, kill matrices, metadata) is CC BY 4.0. Subject programs keep
  their own terms: SQLite is public domain; DuckDB is MIT; Z3 is MIT; grep is GPL-2.0-or-later; the Siemens programs
  come from SIR. SIR programs, SIR test inputs and the grep input files are not in the packages; `fetch_inputs.sh`
  downloads them. The packages do hold data derived from them (follow-up inputs, coverage, outcomes). Whether SIR's
  terms allow publishing that derived data has not been confirmed yet: we asked the SIR maintainers on <date>
  (DATASET_TODO_v2 item 22), and the reply will be recorded here.
* **Errata.** A reported error is checked against the package and the build scripts. An error that changes a number
  in a published package or paper gets a new Zenodo version under the same concept DOI, an `Erratum` entry in
  `CHANGELOG.md` (what was wrong, which files and numbers changed, since which version) and a note in the package
  README. Any other fix goes into the next planned version.
