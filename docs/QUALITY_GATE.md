# MTEval Dataset Quality Audit

`mteval dataset audit <subject>` (or `mteval.dataset.quality.audit_dataset`) inspects one subject package and
produces a **report**, not a rating. It replaces the former 14-check "CERTIFIED_GOLD" certification, whose pass
count hid which problem mattered, rejected clean packages (it expected a layout the published packages do not
use) and could not detect fabricated ground truth.

A report **passes when it has no errors**. Warnings never fail the audit; they are measured properties that bias
results if ignored. Every number behind a finding is in `report.metrics` (and `--json report.json`).

```bash
mteval dataset audit ~/.cache/mteval/subjects/sqlite            # full audit, hashes every file
mteval dataset audit sqlite --skip-hashes --skip-exec            # quick structural audit
mteval dataset audit sqlite --json sqlite_audit.json
```

## Errors (the dataset must not be used)

| ID | Check |
|:--|:--|
| S1 / S2 | required files present (`subject_meta.json`, `pairs.json`, `clean.json`, `mutants_all.json`, `elements.npz`, `elements_meta.json`, `MANIFEST.sha256`); JSON readable |
| I1 | every file matches `MANIFEST.sha256` |
| P0, P1, P2, P4 | pairs non-empty; ids unique and contiguous `0..N-1` (the loader indexes by id); every pair has an MR label; `subject_meta` pair count equals `pairs.json` |
| P5 | input files referenced by pairs exist |
| B1 | `clean.json` covers every pair |
| G1, G2 | mutant ids unique; mutant count equals `subject_meta.ground_truth.mutants` |
| G3 | every kill/crash/timeout index is a valid pair index |
| G8 | no kills on a mutant marked unreached (`reached = 0`) |
| G10 | no kills on pairs that already fail on the unmutated program (error when `restricted_to_valid_pairs`) |
| C2, C3, C4 | coverage arrays exist for every pair and arm; indices stay inside the declared element universe; hit counts are non-negative and aligned |
| U1, U3 | (unless `--skip-exec`) the package loads through `Subject` and `C_stmt`, `C_diff`, `MS_mt` are finite on a sample suite |

## Warnings (measured, thresholds in `mteval/dataset/quality.py`)

| ID | Warns when | Why it matters |
|:--|:--|:--|
| G5 | > 10% of killed mutants are killed only through (mutant, pair) cells that also crashed | A crash in one arm changes the output and looks like an MR violation. Use `kill_matrix_strict`; raw scores are an upper bound |
| G6 | fewer than 20 killed mutants | too thin to rank metrics |
| G7 | > 1% of mutants crash on >= 90% of pairs | any test detects them; they inflate crash-counting scores |
| G9 | < 50% of mutants are reached by any pair | scores over all mutants (`MS_mt`) are compressed; prefer `MS_mt_rel` or the reached subset |
| C1 | coverage universe < 100 lines | coverage metrics have many ties |
| C5 | > 80% of sampled pairs have identical coverage in both arms | common-path blindness: differential metrics have little to work with |
| P3, P6, P7 | MR imbalance (< 0.2), zero-byte inputs, pairs whose two inputs are identical | |
| B2 | > 5% of pairs fail on the unmutated program | |
| I2 | files not covered by the manifest | |
| V1 | no toolchain/provenance recorded | how the kills were produced cannot be audited |
| U2 | a sample metric is exactly 0.0 | |

## What the audit cannot do

It checks internal consistency and measured properties. **Self-consistent fabricated data passes the structural
checks** (for example mutants whose kills were drawn at random among the pairs covering a line are consistent with
coverage by construction). Provenance (`toolchain`, how mutants were built and run) is therefore reported and must be
reviewed by a human; the audit does not certify it.

## Python API

```python
from mteval.dataset.quality import audit_dataset

report = audit_dataset("/path/to/subject", live_exec_test=False)
report.passed                 # True when there are no errors
report.errors, report.warnings
report.metrics["kill_rate_among_reached"]
report.to_dict()              # JSON-serialisable
```

## Loader support for the warnings

`Subject` exposes the corresponding data views: `telemetry["kill_matrix"]` (as shipped),
`telemetry["kill_matrix_strict"]` (kills minus crash cells), `telemetry["crash_matrix"]` (crashes and
timeouts, including the `timedout` field), `telemetry["mutant_reached"]`, `telemetry["mutant_crash_dominated"]`
and `telemetry["mutant_valid"]`.
