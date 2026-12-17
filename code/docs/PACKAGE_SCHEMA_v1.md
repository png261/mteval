# MTEval package schema v1 (approved 27/11/2026)

Status: approved by the group lead (Chi) on 27/11/2026. Open points kept as defaults: one `pairs.json` file;
suites 1..10 are the fixed evaluation design; the data license is still to be decided. Converter:
`code/factory/release_v1/release/to_schema_v1.py` (10 packages converted and checked on 27/11). The quality gate
(`mteval/data_loader/quality.py`) still checks the older v1.2 layout and must be updated.

## Goals

1. **One layout for every subject.** A reader written for one package reads all of them: same files, same field names,
   same meaning. Subject-specific details live in clearly marked optional fields.
2. **Reusable on its own.** Someone outside the team can load the data, understand every field, check its integrity and
   rebuild it, with nothing but the package and the public sources it names.

This replaces the v1.2 layout in `DATASET_SPEC.md` for the release packages. That spec asks for files that some
subjects cannot have (for example `real_defects.json` for subjects without real faults); here such files are optional.

## Layout

```
mteval_<subject>_v1/
├── README.md               required  how to load, field meanings, deviations, citation (generated)
├── subject_meta.json       required  identity, provenance, toolchain, counts, deviations
├── mr_spec.json            required  the MRs, machine-readable
├── pairs.json              required  test pairs and their inputs
├── clean.json              required  validity of each pair on the original program
├── outputs.jsonl           optional  per pair and side: exit status, output digest, time (needs a rerun)
├── elements.npz            required  coverage arrays
├── elements_meta.json      required  index of coverage elements
├── mutants_all.json        required  mutant catalogue with results
├── mutants/m<k>.json       required  one file per mutant (same records as mutants_all.json)
├── population.json         required  every mutant Mull lists, and how the run set was chosen
├── faults/<version>.json   optional  seeded faults (SIR programs)
├── realbugs.json           optional  real bugs (SQLite)
├── realbugs_selected.json  optional  the real-bug list with check-ins and links (with realbugs.json)
├── inputs/ or fu/ or sql/  as needed input files shipped with the package
├── fetch_inputs.sh         optional  downloads inputs that are not redistributed, checks inputs.sha256
├── inputs.sha256           optional  checksums of downloaded inputs
├── expected_metrics.json   required  reference values a reader must reproduce (see below)
└── MANIFEST.sha256         required  SHA-256 of every other file
```

Next to the packages, once per release (not per subject):

```
DATASHEET.md     what the dataset is for, how it was collected, known biases and limits (see below)
CITATION.cff     how to cite the dataset and the studies it reuses
LICENSE          license of the data we produced; subject programs keep their own licenses
CHANGELOG.md     what changed in each package version and why
```

## subject_meta.json

| Field | Type | Meaning | Now |
|---|---|---|---|
| `schema_version` | string | `"mteval-package/1"` | missing |
| `package_version` | string | version of this subject's package, e.g. `1.1.0`; bumped on every change, listed in `CHANGELOG.md` | missing (the SIR packages changed on 27/11 without a version bump) |
| `runtime` | object | everything a time or timeout depends on: per-side timeouts (`T_SIDE`, gcov timeout 5 s), `MAX_TO`, stdout cap, container memory, cores per run, CPU model of the build server, seeds (pair generation, mutant sample, suite split) | in scripts and the repo README only |
| `requires` | string | reader versions that understand this package, e.g. `mteval>=0.6` | missing |
| `subject`, `tier` | string | subject id; `small`, `medium` or `large` | yes |
| `system.name`, `system.version` | string | program and exact version or commit | inside free text `system` |
| `system.source_url`, `system.source_sha256` | string | where the source comes from, checksum of the archive | free text / README of the repo |
| `system.license` | string | license of the subject program (SPDX id where possible) | missing |
| `mrs` | list | MR ids, same as in `mr_spec.json` | `mr_labels` |
| `generation` | object | tool and version that built the pairs, seed, source test pool | partly in free text |
| `toolchain` | object | compiler and flags for each build (coverage, mutants, faults), gcovr and Mull versions, Mull operator set, Docker image digest | free text |
| `counts` | object | `pairs`, `valid_pairs`, `invalid_pairs`, `mutants_population`, `mutants_run` | spread over several keys |
| `ground_truth` | object | summary of kills (restricted to valid pairs), crashes, before/after filtering | yes |
| `seeded_faults`, `real_bugs` | object | summaries when `faults/` or `realbugs.json` exist | SIR, SQLite |
| `deviations` | list of strings | every known difference from the original study (ratio 0.999, stdout cap, cov_empty, ...) | partly in `mrs` / `mutants` text |
| `limitations` | list of strings | e.g. no equivalent-mutant filter | Zenodo text only |
| `release`, `created` | string | release name, date | `release` |

## mr_spec.json

One object per MR:

| Field | Meaning |
|---|---|
| `id` | MR id used in `pairs.json` (`xie_mr1`, `norec`, `fusion_sat`, ...) |
| `source` | paper and section the MR comes from |
| `description` | how the follow-up input is built from the source input |
| `relation` | machine-readable output relation: one of `eq`, `count_eq`, `subset`, `superset`, `pt_upper`, `pt_subset`, `norec_count`, `tlp_union`, `sat_consistent`, ... |
| `relation_args` | parameters of the relation, if any |
| `checker` | the function that implements it (`sir_rel.check`, the artifact harness of Ba et al., ...) |

Large-tier pairs carry no relation today: the MR name implies it, and the check lives in the artifact harness.

## pairs.json

| Field | Type | Meaning | Now |
|---|---|---|---|
| `id` | int | 0 .. n-1, stable across releases | yes |
| `name` | string | id given by the generator | yes |
| `mr` | string | MR id | yes |
| `suite` | int | 1..10: the original sampled suites (100 pairs per MR where available); 0: other pairs | yes |
| `src_test` | int or string | source test of the pool the pair was derived from | SIR only |
| `a`, `b` | Input | the two sides | **three different encodings today** |

**Input**, one encoding for all subjects:

```json
{"argv": ["-E", "-e", "[a-c]", "{files}/tcas.c"], "stdin": "{inputs}/input/inp.18", "file": null}
```

* `argv`: command-line arguments (empty list when none); `stdin`: a path or `null`; `file`: the main input file
  passed by the harness (SQL script, SMT file, TVM program) or `null`.
* Paths start with a root placeholder: `{pkg}` (shipped in the package), `{inputs}` (downloaded by
  `fetch_inputs.sh`), `{files}` (grep input files, downloaded).
* Today: large tier `"a": "sql/..."` (path), SIR `{"args", "stdin": "inputs:..."|"fu:..."}`, tcas a bare argument
  list, grep `@F/<file>` inside `args`. The converter rewrites all of them; no data changes.

## clean.json

`{"<id>": {"status": ..., "reason": ..., "t_a": s, "t_b": s}}`

* `status`: `pass` (valid: the MR holds on the original program, deterministically), `fail` (the MR is violated on
  the original), `nondet_or_status` (outputs differ between two runs, or a side ended abnormally; `nondet` in
  earlier drafts, also accepted), `cov_empty` (one side has no coverage), `cov_corrupt` (the program overwrote
  the gcov counters of a side: gcovr failed or a count is above 10^9; print_tokens2), `error`.
* Only `pass` pairs are valid; every kill list in the package is a subset of them.
* Now: status only for SIR; large tier also has `t` (one time, not per side).

## outputs.jsonl (optional)

Decided 27/11/2026: optional, not required (Ba et al.'s artifact and most MT benchmarks ship no outputs).
Without it, users cannot re-check validity or kills without rerunning the programs, and output-based measures
are not available. When present: one line per pair and side, on the original program:
`{"id": 12, "side": "a", "exit": 0, "signal": null, "timeout": false, "stdout_sha256": "...", "stdout_bytes": 451, "t": 0.012}`

Needed to re-check validity and kills without rerunning, and for output-based measures. Small programs may also store
the normalized stdout. Not in any package today: the clean phase has to run again (SIR: minutes to hours; large tier:
about a day per subject).

## Coverage: elements.npz and elements_meta.json

Unchanged from today (all packages already agree):

* `elements.npz`: for pair `p` and side `s`, `p_s_line` (indices of covered lines), `p_s_hits` (floor(log2(count))
  of those lines, so 0 = executed once), `p_s_branch`, `p_s_func`. Since 03/12/2026 (SIR 1.2.0, large tier 1.1.0) also
  `p_s_line_count` and `p_s_branch_count`: the raw gcov count of each element of `p_s_line` / `p_s_branch`, same
  order (uint32); `elements_meta.json` lists them in `count_arrays`.
* `elements_meta.json`: `n_line`, `n_branch`, `n_func`, `lines` (`"file:line"` of each line index), `section`, `mrs`,
  `kinds`. `n_line` is the denominator of line coverage: every line gcov reports for the measured binary.

## Mutants: population.json, mutants_all.json, mutants/

* `population.json` (replaces `mull_population.json` + `sample.json`): every Mull mutant (id, operator, file, line,
  column, `covered`), the selection rule (`all`, `all covered`, or `uniform sample`), seed and size. Today the SIR
  packages have no population file and grep keeps `sample.json`.
* Mutant record: `mid` (int), `id` (Mull id), `op`, `file`, `line`, `elem`, `status`, `reached` (number of pairs,
  valid or not, whose a or b side runs the mutated line), `kills`, `crashes`, `timedout` (valid pair ids),
  `aborted_after_timeouts`, and `equivalent` (`null` until an equivalence filter runs). All packages have these
  fields today except `equivalent` and `aborted_after_timeouts`.
* `cell_status` (optional, added 14/12/2026, DATASET_TODO_v2 item 1): one outcome per (mutant, valid pair) cell,
  `{pair id: "violated" | "crash" | "timeout" | "output_cap"}`; a valid pair that is not listed is `pass`. `violated`
  = the MR is violated with both sides ending normally (a strict kill); `output_cap` = a side went over the 16 MB
  stdout cap (SIGXFSZ, rc −25) and is counted as a crash. It must agree with the lists: `violated` = `kills` −
  `crashes` − `timedout`, `crash` + `output_cap` = `crashes` − `timedout`, `timeout` = `timedout`; the validator
  checks this. Without the field, readers derive it from the lists (timeout before crash before violated), so the
  strict kill matrix is the same either way. The strict counts differ from the raw `kills` because a crash or timeout
  cell is also listed in `kills` (SQLite 960 raw, 735 without crash cells, 732 also without timeout cells).
* `op` is the Mull operator. The three large systems use Mull's `cxx_default` group and SIR/grep use `cxx_all`; the
  18 `cxx_default` operators (the union seen in the SQLite, DuckDB and Z3 packages) are `cxx_add_to_sub`,
  `cxx_sub_to_add`, `cxx_mul_to_div`, `cxx_div_to_mul`, `cxx_rem_to_div`, `cxx_minus_to_noop`,
  `cxx_pre_inc_to_pre_dec`, `cxx_post_inc_to_post_dec`, `cxx_eq_to_ne`, `cxx_ne_to_eq`, `cxx_gt_to_le`,
  `cxx_ge_to_lt`, `cxx_lt_to_ge`, `cxx_le_to_gt`, `cxx_gt_to_ge`, `cxx_ge_to_gt`, `cxx_lt_to_le`, `cxx_le_to_lt`.
  Filtering on them gives the common operator set of DATASET_TODO_v2 item 4.
* `mutant_subsumption.json` (optional, written by `tools/publish/make_subsumption.py`): `minimal_mutants`, the
  dynamic minimal set (Ammann et al., ICST 2014; one mutant of lowest `mid` per kill set with no strict subset) from
  the raw `kills` on valid pairs, which the loader uses for `MS_mt_min` instead of recomputing it;
  `minimal_mutants_strict`, the same from strict kills, without the MRs in `strict_excluded_mrs` (Z3: `sae`, as the
  paper's ground truth); `killed` and `killed_strict` count the killed mutants behind each set.

## Seeded faults and real bugs (optional)

* `faults/<version>.json`: `version`, `defines`, `built`, `kills`, `crashes`, `timedout`, `aborted_after_timeouts`;
  `faults/orig.json` is the control build of the original program and must kill nothing. Present in the six SIR
  packages since 27/11.
* `realbugs.json`: per bug `status` (`ok`, or `build_fail:<reason>` with no other field); an `ok` bug also has
  `oracle`, `date`, `title`, `fix`, `detect` (pair ids), `na`, `counts`, `bug_test_reproduces`. The bug list with
  check-ins (`fix`, `parent_fossil`), report test and links is in `realbugs_selected.json`. SQLite only (84 bugs, run
  27/11).

## expected_metrics.json (reference values)

The numbers a correct reader must reproduce from this package, so a user can check their loader before using it:
per MR and per original suite (1..10), line, branch and function coverage, MC (line), mutation score on valid pairs,
and the counts of valid pairs, kills and crashes. Generated by the packer from the package itself, with the formulas
written next to them (for example: suite line coverage = |union of covered lines of both sides| / `n_line`).

## Evaluation protocol

So that studies using the dataset can be compared, the README of the release fixes one default protocol:

* suites: the original suites 1..10 per MR (100 pairs, or fewer where an MR has fewer valid pairs); other designs
  (random suites of size k) are allowed but must state k and the seed;
* only valid pairs (`clean.json` status `pass`); kills, crashes and timeouts kept apart;
* ground truth: mutation score over the run set of mutants (sample estimates scaled as in `population.json`), and,
  where present, seeded faults and real bugs reported separately;
* the statistic used to relate a measure to the ground truth (rank correlation across suites, with the test and
  correction used), reported per subject and MR before any pooling.

## Dataset-level documents

* `DATASHEET.md`, following "Datasheets for Datasets" (Gebru et al., CACM 2021): purpose (evaluating adequacy measures
  for metamorphic testing), composition (subjects, tiers, MRs, counts), collection (generators, seeds, pools
  regenerated where the original was not published), known biases (one random SQLancer database per DBMS pool;
  mutant samples; SAE pairs invalid by design; CVC4 mutants only in the driver), intended and unintended uses,
  maintenance (who, where to report problems).
* `CITATION.cff`: the dataset DOI plus the studies whose subjects, MRs and pools it reuses (Ba et al. 2026, Xie et
  al. 2013, Cao et al. 2013, SIR).
* `LICENSE`: for the data we produced (pairs, coverage, kill matrices); the subject programs and SIR objects keep
  their own terms and are fetched, not redistributed.
* `CHANGELOG.md`: one entry per package version (what, why, which files), e.g. "SIR packages 1.1.0 (27/11/2026): add
  faults/ and seeded_faults; data files unchanged".

## Versioning and determinism

* Each Zenodo release gets its own DOI; package versions follow semantic versioning (major = schema change, minor =
  new files or fields, patch = corrections).
* The reader (`mteval`) states which `schema_version` it supports; the validator is released with it.
* The README says what is deterministic (coverage, kills on SIR programs) and what is not (times; outcomes near a
  timeout; large-tier runs where `nondet` pairs were excluded), so users know which numbers to expect exactly.

## Integrity and reproduction

* `MANIFEST.sha256` lists every file but itself; a package is valid only if `sha256sum -c` passes and no file is
  missing from it.
* `fetch_inputs.sh` (today `fetch_sir.sh`, `fetch_grep_inputs.sh`) downloads what is not redistributed and checks
  `inputs.sha256`.
* `README.md` names the scripts and pinned versions that produced the package (repo `code/factory/release_v1`).
* `mteval dataset validate <subject> --verify-hashes` checks a package against this schema: the manifest, required
  files and fields, `counts`, pair ids and Input encoding, `mr_spec.json`, `clean.json` statuses, kills, crashes and
  timeouts on valid pairs only, the control build `faults/orig.json`, coverage indices, and every row of
  `expected_metrics.json` recomputed (`mteval/dataset/schema_v1.py`; tests in `tests/data/test_schema_v1.py`).

## What changes per package

| Change | Large (SQLite, DuckDB, Z3, CVC4, TVM) | SIR + grep | Needs a rerun |
|---|---|---|---|
| `schema_version`, structured `system` / `toolchain` / `generation`, `deviations`, license | yes | yes | no |
| `mr_spec.json` | write from the artifact harness | write from `sir_rel.py` | no |
| One Input encoding in `pairs.json` | `file` | `argv` / `stdin` | no |
| `clean.json`: `status` (large tier also keeps its total time `t`) | as now | as now | no |
| `outputs.jsonl` (optional, not planned for v1) | – | – | yes |
| `population.json` | merge `mull_population.json` + `sample.json` | write from `mutants_all.json` (all) | no |
| `equivalent`, `aborted_after_timeouts` in mutants | add (`null` / from run logs) | add | no |
| `README.md` per package | yes | yes | no |
| `fetch_inputs.sh` + `inputs.sha256` (rename) | – | yes | no |
| `package_version`, `runtime`, `requires`; `expected_metrics.json` | yes | yes | no |
| Release-level `DATASHEET.md`, `CITATION.cff`, `LICENSE`, `CHANGELOG.md` | once | once | no |

## Questions for the team

1. Keep `pairs.json` as one JSON file, or switch to `pairs.jsonl` for large subjects?
2. (Decided 27/11: `outputs.jsonl` optional, not in v1.)
3. Is `suite` 1..10 with 100 pairs per MR the fixed evaluation design, or should `suites.jsonl` define more designs?
4. Which license field for SIR programs (SIR terms of use) and for test pools we generated (CC BY 4.0?)?
