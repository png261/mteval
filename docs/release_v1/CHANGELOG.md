# Changelog: MTEval v1 packages

## 09/12/2026: v1.0 published

* Zenodo record 10.5281/zenodo.24424157 published as version v1.0 (open access, CC-BY-4.0); concept DOI
  10.5281/zenodo.24424156. The 11 packages are the ones listed in `mteval/data/catalog.json` (MD5 checked against the
  record before publishing), plus `defect4mr_scientific.tar.gz` carried over unchanged. Creators: the eight authors of
  the paper.

## 07/12/2026: whole Mull population for SQLite

* SQLite 1.2.0: 19,328 of 19,361 mutants instead of the sample of 2,000; the 6,145 on covered lines were run (on two
  machines with the same Docker image). 33 need more than 6 h of one worker and are excluded (k1179 and k1886 were in
  the sample). The other mutants k0-k1999 keep their records; pairs, coverage and raw counts are unchanged.
* The new kills were re-run with the plain Mull binary, as the sample's were on 28/11: 18,180 of 387,407 kill cells
  are not reproduced and are moved to `kills_not_reproduced`; 960 of 968 killed mutants stay killed.

## 04-06/12/2026: whole Mull populations for Z3, DuckDB and grep; CVC4 withdrawn

* Z3 1.2.0 (04/12): all 6,628 mutants instead of the sample of 2,000; the 1,306 on covered lines were run.
* DuckDB 1.2.0 (06/12): 14,328 of 14,363 mutants (35 excluded: 5 hang, k11118 runs out of memory, 29 need more than
  6 h of one worker); the 4,053 on covered lines were run.
* grep (06/12): all 2,986 mutants instead of the 1,586 on covered lines; the other 1,400 are executed by no pair and
  are not killed. `expected_metrics.json` mutation score now divides by 2,986.
* In all three, mutants of earlier packages keep their records; pairs, coverage and raw counts are unchanged.
* CVC4 (06/12): withdrawn from the deposit; its 125 mutants are all in the command-line driver and none is killed on a
  valid pair.

## 03/12/2026: SIR 1.2.0, SQLite / DuckDB / Z3 1.1.0, CVC4 1.1.0: raw execution counts

Only `elements.npz` (new members), `elements_meta.json` (`count_arrays`), `subject_meta.json` (`package_version`,
`coverage_counts`), `README.md` and `MANIFEST.sha256` change. The existing members of `elements.npz` are byte for byte
the same; pairs, kills and `expected_metrics.json` are unchanged.

* `elements.npz` gains `<id>_<a|b>_line_count` and `<id>_<a|b>_branch_count`: the gcov execution count of each covered
  line and branch outcome, aligned with `_line` / `_branch`. Before, branches were 0/1 and lines only had
  `_hits` = floor(log2 count), so Cao et al.'s BFMD / BFHD equalled BCMD and SFMD / SFHD used log2 buckets.
* Source: the raw coverage of the original runs (no rerun). `code/factory/release_v1/release/add_counts.py` re-derived
  every side's line and branch indices and hits from it and found them equal to the stored arrays before adding counts.
* mteval reads them as `telemetry["line_counts"]` / `telemetry["branch_counts"]`; SFMD, SFHD, BFMD, BFHD use them.

## 28/11/2026: SIR 1.1.1, SQLite / DuckDB / Z3 1.0.2 (CVC4 unchanged)

Only `README.md`, `subject_meta.json` and the mutant records change. Pairs, coverage, kills and `expected_metrics.json`
are unchanged (checked against the previous MANIFEST).

* SIR programs: each mutant record has `aborted_after_timeouts` again (the SIR packer had dropped it). Flagged mutants
  stopped after 50 timeouts, so their kill lists are lower bounds: replace 43, grep 79, print_tokens 28, schedule 6,
  schedule2 5, print_tokens2 4.
* `kill_stability` in `subject_meta.json`: the result of re-running a seeded sample of 200 stored cells.
* A limitation now says when a kill cell is also a crash cell: SQLite 8,244 of 40,870, DuckDB 2,801 of 11,756, Z3 6.
* DuckDB: some kills depend on the number of cores (deviation added, `runtime.cores_per_run` = 6). The deviation text
  about the test pool is now in the package too.
* print_tokens, print_tokens2: deviation added for xie_mr1, which does not hold for keywords without letters ('=>').
* SQLite: deviation for MC of MR distinct (seed experiment: new pools give 1.25-1.90 %, ours 1.05 %, Ba et al. 2.14 %).
* SQLite (28/11, before this entry): every fork-server kill was re-run with the plain binary, and the 2,869 kill cells
  that did not reproduce were removed (`kill_verification`).

## 27/11/2026: schema v1 (not yet released)

* All packages converted to `mteval-package/1` (`docs/PACKAGE_SCHEMA_v1.md`): one input encoding in `pairs.json`;
  structured `subject_meta.json`; new `mr_spec.json`, `population.json`, `expected_metrics.json`, `README.md`;
  `fetch_inputs.sh` replaces `fetch_sir.sh` / `fetch_grep_inputs.sh`. Coverage and kill data unchanged.
* Package versions: 1.1.0 for the SIR programs (they also gained seeded faults), 1.0.1 for the others.

## 27/11/2026: SIR seeded faults

* tcas, tot_info, replace, schedule, schedule2, grep: `faults/` (every SIR faulty version run on every valid pair;
  `faults/orig.json` control with no kills) and `seeded_faults` in `subject_meta.json`. Other files unchanged
  (checked against the previous MANIFEST).

## 27/11/2026: new subjects

* CVC4 (coverage and MC only), schedule (ratio 0.999 deviation), grep, schedule2.

## 26-27/11/2026: Z3

* Z3 added; two pairs with an empty coverage side marked `cov_empty` (ids 346, 862).

## 24/11/2026: first preview

* SQLite, DuckDB, tcas, tot_info, replace. DuckDB kills restricted to valid pairs.
