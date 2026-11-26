# MTEval Dataset Quality Plan (Definition of Done)

Goal: stop open-ended fixing. A dataset release is **done** when every Tier 0 and Tier 1 gate below passes. Everything else is
documented as a limitation and scheduled for the next version.

## Frameworks this plan is based on
| Framework | Used for |
|:--|:--|
| Datasheets for Datasets (Gebru et al., 2018) | Documentation: motivation, composition, collection, uses, maintenance |
| ACM artifact badges (Available / Functional / Reusable) | Release gates for the artifact track |
| ISO/IEC 25012 data quality characteristics | Checklist: accuracy, completeness, consistency, credibility, traceability |
| Benchmark validity (construct / internal / external) | Does the data measure what the paper claims? |

## Step 0. Claims first (day 1)
List the sentences the paper will say about the data; every requirement is derived from one.

| ID | Claim | Dataset property it needs |
|:--|:--|:--|
| C1 | "49 real defects (34 verified) from N libraries" | Every defect pinned, reproducible, counted from one source (the JSON) |
| C2 | "On verified defects the MR passes on fixed and is violated on buggy" | Stored two-arm oracle result per defect |
| C3 | "Metric X does / does not predict real-defect detection" | Enough cases, no size confound, mutants exist |
| C4 | "v1-preview subjects have trustworthy kill matrices" | audit: 0 errors, measured warnings reported |
| C5 | "Anyone can reproduce the numbers" | Checksums, pinned environment, one command |

## Gates

### Tier 0: blockers (a failure makes a claim false)
| Gate | Check (automated) | Status 2026-11-25 |
|:--|:--|:--|
| T0-1 Catalog integrity | `verify_real_defects.py` 0 errors; every URL resolves (--online) | Not yet checked online (E-SUNDIALS-008 links mfem/mfem#5004, which is correct: the fix commit says "fixes mfem/mfem#5004") |
| T0-2 Pinned revisions | every `verified_full` has a 40-char SHA for buggy and fixed arm | Open: 29 of 34 incomplete |
| T0-3 Oracle result stored | per verified defect: `fixed=PASS`, `buggy=VIOLATED`, tool versions, date | Open: asserted in docs, not stored |
| T0-4 Package integrity | `mteval dataset audit` 0 errors on every released package; manifest hash checked on load | Passing for v1-preview; Defect4MR archive md5 not enforced in code |
| T0-5 No stale claims | docs match the code (counts, badges, check names) | Open: see "Doc drift" |

### Tier 1: required for the claims
| Gate | Check | Threshold |
|:--|:--|:--|
| T1-1 Sample size | verified defects with mutants and a real-defect face | >= 30 (now 34) |
| T1-2 Size control | headline result uses size-controlled tau; reported with and without the 1-MR group | both reported |
| T1-3 Uncertainty | case-level bootstrap CI, fixed seed, seed logged | CI in every table |
| T1-4 Ground-truth contamination | crash-dependent kills reported per subject; strict matrix used for headline | reported, strict used |
| T1-5 Reproducibility | clean-checkout run of `reproduce_all.sh` regenerates tables bit-for-bit or within stated tolerance | one outside reviewer or a clean container |
| T1-6 Static checks | tests, ruff, mypy clean | 0 failures |

### Tier 2: document, do not block
Empty or log-like `mechanism` fields; inconsistent project names; 15 `candidate_full` defects without mutants (label as
unverified, exclude from headline numbers); pattern imbalance (m_conv 26 vs m_adj 2); extra v1-preview subjects. Each gets one
line in the Limitations section with its effect on the claims.

## Stop rule
1. A new fix is allowed only if the answer to "which claim or Tier 0/1 gate breaks without it?" is a specific ID.
2. All Tier 0 and Tier 1 gates pass in CI (`--strict`) -> freeze, tag, deposit (new Zenodo version), write the changelog.
3. Anything found afterwards goes to the next version, unless it makes a published claim false (then publish an erratum).
4. Time-box each pass to one week. If a gate cannot pass in the box, narrow the claim instead of extending the work.

## Work plan

| Week | Work | Output |
|:--|:--|:--|
| 1 | Fix T0-1 (links, names), fill empty mechanisms, fix ruff/mypy, correct doc drift | clean catalog, T1-6 green |
| 1-2 | T0-2: resolve and pin SHAs for the 34 verified defects (`--online`, use `gh`); record unresolvable ones as "unpinned" with reason | 0 pin warnings on verified set |
| 2-3 | T0-3: write `tools/repro/verify_two_arm.py`; run buggy and fixed arms, store `oracle_results.json`; downgrade any defect that fails to `candidate_full` | claim C2 backed by data |
| 3 | T1-2/T1-3: lock the experiment (seed, versions); add AUC as a cross-check for tau ties; regenerate tables | frozen `experiments/outputs` |
| 4 | T0-4/T0-5/T1-5: enforce archive md5, generate census table from the JSON, clean-container reproduction, outside reviewer | all gates green |
| 4 | Freeze: tag, Zenodo version, changelog, Limitations section (Tier 2 list) | release |

Add a single gate runner (`tools/repro/check_release.py --strict`) that runs every automated check above and prints the gate table.

## Phase 1 result: what the current 34 cases can support
Measured by `experiments/run_dataset_controls.py` (output: `experiments/outputs/dataset_controls.md`, seed 0).
- The pipeline works: truth + small noise recovers tau close to 1; shuffled truth gives tau about 0; observed overall taus match the published table.
- The overall tau (0.18 to 0.25) is group membership: the targeted relation (T1) scores and detects more than the baseline relations (B1, B2).
  Inside size groups the taus are 0.01 to 0.09 for every kill-matrix metric (inside-group shuffle p from 0.24 to 0.92). Only MR_div is
  nominally significant (p 0.01 to 0.04, not corrected for 8 metrics), and its sign flips between overall (negative) and inside groups
  (positive).
- Power is low: a planted within-group tau of about 0.1 is detected 27% of the time and about 0.2 about 74% of the time (optimistic, units
  treated as independent). The data cannot tell a within-group tau of 0.1 from 0.
- Construct issue: the published truth is the mean over a suite's relations, which falls mechanically as suites grow (tau of suite size
  against truth is -0.75). The union truth (any relation detects) is the usual meaning of "the suite finds the defect" and gives the same conclusions.
- Consequence for the plan: more cases or more variation in suite quality (Phase 3) will change the conclusions more than polishing
  (Phase 2). Report within-group results as the headline and the overall tau only as a group-level effect.

## Doc drift found in the audit (T0-5)
- `docs/ARTIFACT_EVALUATION.md` still advertises "14/14 Passed GOLD" and "24/24 tests"; the audit is now errors plus warnings
  (`docs/QUALITY_GATE.md`) and the suite has 289 tests.
- README says 20 libraries; `docs/DEFECT4MR_BENCHMARK.md` says 22 repos; the catalog has 24 distinct project strings.
- `docs/DEFECT4MR_BENCHMARK.md` says every link resolves and the oracle result is PASS/VIOLATED for all 34; only existence of links
  is checked by the script.

## Datasheet (fill once, at release)
Motivation; composition (counts per status, pattern, project); collection (how defects were found, selection bias: only defects
with public fixes, MR-expressible); labeling (who verified, how); known limitations (the Tier 2 list); uses and non-uses (not a
sample of all bugs); distribution and licence; maintenance (versioning, contact, erratum policy).
