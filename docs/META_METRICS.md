# Meta-metrics: judging the adequacy metrics

A **meta-metric** answers one question about an adequacy metric (C_stmt, C_diff, ...):
*do suites that the metric scores higher really detect more faults?*
Input is, per suite: the metric score, the fault-detection result (mutation score or real-defect
score) and the suite size. Implementation: [`mteval/meta_analysis/meta_metrics.py`](../mteval/meta_analysis/meta_metrics.py)
(registry `META_METRICS`, entry point `evaluate_all`). Tests: `tests/test_meta_metrics.py`, `tests/test_meta_metrics_extra.py`.

## 0. Result in one page

* **Meta-metric to use:** report raw `kendall_tau` **and** the size-adjusted `partial_kendall` (cross-check `fixed_size_kendall`), plus `incremental_r2` as the regression-style check. Reason: they are the only ones that are not fooled by suite size in simulation (3% false positives on a size-only metric vs 100% for raw correlations) and the only ones that push the junk baseline `C_random` (a pure size proxy, tau = 1.00 with size) down on real data.
* **Ranking of the 12 existing adequacy metrics** (size-adjusted Kendall tau, pooled over subjects, same order for both targets):

  | adequacy metric | vs mutation score (13 subjects) | vs real defects (10 well-resolved subjects) |
  |---|---:|---:|
  | C_branch / C_stmt | +0.249 / +0.245 | +0.145 / +0.146 |
  | D_info | +0.203 | +0.116 |
  | C_common = C_pair | +0.154 | +0.137 |
  | C_diff = C_hit_diff | +0.109 | +0.015 |
  | A_comp, C_gain, C_diff_entropy | +0.10 to +0.11 | about 0.00 to +0.01 |
  | D_dist | +0.103 | +0.046 |
  | C_random (junk baseline) | **raw +0.468 (rank 1), adjusted 0.000** | raw +0.329, adjusted 0.000 |

  Statement/branch coverage are the best predictors on this data; the metamorphic-specific `C_diff` has a positive but clearly lower association and is significantly *worse* than `C_stmt` on 2 of 13 subjects (real defects), never better.
* **Biggest caveat:** on real defects, the fault vector of several subjects is almost binary, which caps any correlation (max attainable tau: `sqlite` 0.14, `z3` 0.24, `duckdb` 0.00). Those three subjects cannot support conclusions about real defects.

## 1. Catalogue (21 in the registry + helpers)

| meta-metric | group | measures | in literature? |
|---|---|---|---|
| `kendall_tau` | association | rank agreement of score and faults, tie-corrected | Yes - Inozemtseva & Holmes 2014, Zhang & Mesbah 2015 |
| `spearman_rho` | association | rank correlation | Yes |
| `pearson_r` | association | linear correlation | Yes - Zhang & Mesbah 2015, Metamorphic Coverage paper |
| `distance_corr` | association | any dependence, unsigned | Statistics literature, not a test-adequacy convention |
| `mutual_info` | association | information shared, unsigned | Same |
| `partial_spearman` | size control | rank correlation after removing size | Same idea as controlling for size (Inozemtseva, Papadakis); Chen et al. call stratification an approximation of it |
| `partial_kendall` | size control | Kendall partial correlation given size | Same |
| `fixed_size_kendall` | size control | Kendall inside equal-size groups, averaged | Yes - "fixed-size suites" design (Inozemtseva, Papadakis, Chekam, Namin) |
| `incremental_r2` | size control | extra R2 of the metric over suite size alone (rank regression) | Yes - "added predictive power over size" recommended by Chen et al. 2020; Gopinath et al. use regression |
| `logistic_gain` | size control | McFadden R2 gain over size for "detected a fault" | Logistic analogue of the above (binary outcome) |
| `point_biserial` | binary outcome | Pearson of score vs "detected a fault" | Yes - Just et al. 2014 |
| `rank_biserial` | binary outcome | 2*AUC - 1 vs "detected a fault" | Yes - Just et al. 2014 |
| `concordance_ratio` | decision | P(better score -> not worse faults) | Project-specific |
| `a12_median_split` | decision | Vargha-Delaney A12, top vs bottom half | A12 is standard (Chekam et al. 2017); the median split is project-specific |
| `auc_roc` | decision | score as detector of above-median suites | Standard statistic; this use is new here |
| `top10_precision` | decision | overlap of metric top-10% and fault top-10% | Project-specific |
| `selection_regret` | decision | faults lost by picking the max-score suite | Project-specific |
| `false_security_rate` | diagnostic | suites scoring >= 0.8 that catch nothing | Project-specific (fixed threshold) |
| `saturation_rate` | diagnostic | suites scoring >= 0.99 that still miss faults | Project-specific (fixed threshold) |
| `false_alarm_rate` | diagnostic | low-score suites that reach max faults | Project-specific |
| `coeff_of_variation` | dispersion | spread of scores, ignores faults | Yes as "sensitivity" in the Metamorphic Coverage paper |

Helpers (not per-metric): `paired_delta_tau` (+ bootstrap CI), `holm_adjusted_pvalues`,
`max_attainable_tau` / `fault_resolution` (cap on any correlation given tied fault values),
`fix_location_overlap` (Metamorphic Coverage's validity check), `normalized_effectiveness`
(Inozemtseva & Holmes), and the existing `dersimonian_laird_meta_analysis` for pooling across subjects.

### Literature (evidence levels)

**[full text]** I extracted and read the PDF; **[via Chen]** described in section 2 of Chen et al. 2020 (and, for the table of prior work, in Chekam et al. 2017), not read directly - the host's TLS certificate failed for Gopinath 2014, Gligoric 2013 and Papadakis 2018 and I did not bypass it; **[abstract only]** web-search abstract, statistic not confirmed.

| paper | what is related to what | statistics / size handling | level |
|---|---|---|---|
| Inozemtseva & Holmes, ICSE 2014 | coverage vs mutation-based effectiveness, 5 Java projects | **Kendall tau** (chosen over Pearson to avoid linearity/normality assumptions); Guildford scale; raw *and* normalized effectiveness; size handled by **fixed-size random suites** (1,000 per size) | [full text] |
| Chen, Gopinath, Tadakamalla, Ernst, Holmes, Fraser, Ammann, Just, ASE 2020 | reviews the studies in this table | size is **neither a confounder nor an independent variable**; stratifying by size is "a crude approximation" of partial correlation with limited, incomparable range; correlation with a binary fault outcome is **bounded** below 1; recommends **multiple regression + effect sizes** / variable selection for the *added* power over size | [full text] |
| Just et al., FSE 2014 | mutant detection vs real-fault detection | **point-biserial and rank-biserial** correlation (real-fault detection is dichotomous), chi-square test, Wilcoxon signed-rank; code coverage controlled as a separate factor | [full text] |
| Chekam et al., ICSE 2017 | statement / branch / mutation coverage vs fault revelation | **Wilcoxon test + Vargha-Delaney A12** effect size; suites of fixed size sampled from a pool (2.5%-15%); top-coverage suites compared with arbitrary same-size suites; also tabulates prior studies | [full text] |
| Zhang & Mesbah, FSE 2015 | assertions vs mutation score | **Pearson and Kendall** correlations; suite size analysed against assertion count | [full text, statistics section] |
| Ba, Jiang, Rigger, *Metamorphic Coverage*, arXiv 2508.16307 | MC vs bugs found by 5 metamorphic testing methods (DBMS/compiler/SMT) | **overlap of covered code with bug-fix locations** (50 of 64 bugs); **Pearson of metric vs number of bugs**; **coefficient of variation as sensitivity** (4x line coverage); time cost vs mutation testing; +41% bugs as fuzzing feedback | [full text] |
| Fu, Sun, Zhang, Liu, *Test Adequacy for Metamorphic Testing*, arXiv 2412.20692 | MR-aware criteria vs **fault detection rate** per adequacy level | average FDR as adequacy rises; no rank correlation seen in keyword scan | [full text, keyword scan only] |
| Papadakis et al., ICSE 2018 | mutation score vs real-fault detection (Defects4J, CoreBench) | correlations with and without size control, fixed-size and random-size suites; weak once size controlled | [via Chen] + [abstract] |
| Gopinath et al., ICSE 2014 | coverage vs mutant detection, 250 Java projects | **regression**; adding test-set size did not improve accuracy | [via Chen, Chekam] |
| Namin & Andrews, ISSTA 2009 | size and coverage vs effectiveness | fixed-size random suites; size and coverage each matter independently; non-linear | [via Chekam] + [abstract] |
| Gligoric et al. ISSTA 2013 / TOSEM 2015; Kochhar et al. SANER 2015 | coverage vs mutants / real bugs | statistic not confirmed (do not claim Kendall) | [abstract only] |

Consequences for this project:

1. **The literature does not agree on size control.** Inozemtseva and Papadakis stratify by size; Gopinath finds size adds nothing; Chen et al. 2020 says stratification misleads. A defensible report shows **raw and size-adjusted numbers together** and names the adjustment.
2. **The metamorphic-testing papers evaluate differently**: fix-location overlap, Pearson vs bug counts across methods, and **CV as sensitivity** - not Kendall over random suites. CV is therefore legitimate as a *discrimination* measure but cannot say whether a metric is *right*; use it only next to a fault-based meta-metric.
3. **Binary or low-resolution fault outcomes bound every correlation** (Chen et al.; Just et al. use biserial coefficients for this reason). Quantified here by `max_attainable_tau` (section 3).
4. I found **no paper that meta-evaluates metamorphic-testing adequacy metrics with Kendall/partial correlation** (search-based, not exhaustive). This project's meta-evaluation is therefore a contribution in its own right.

Not implemented: probabilistic coupling between test goals and faults (Chen et al.) - it needs per-test-goal data that the suite-level JSON does not contain.

## 2. Fidelity of the port

Every function that existed in `experiments/run_ultimate_meta_metrics_evaluation.py` was compared against its library counterpart on all 312 (subject x target x metric) cases of the real data:

* **12 of 14 identical** (max difference <= 6e-11): Kendall, Spearman, Pearson, distance correlation, mutual information, partial Spearman, concordance ratio, A12, false security, saturation, false alarm, CV. Delta-tau (point estimate, CI, p) and Holm-adjusted p-values are identical too.
* **2 differ on purpose: `top10_precision` and `selection_regret`.** The original breaks ties by array position. Re-ordering the same suites changed the original `top10` value in **105 of 156** cases and the library's in **0 of 156**. The library averages over ties.
* Also fixed in the port: the original Pearson p-value was a constant 0.001 (library returns the real p-value), and two different functions were both called `holm_bonferroni_correction` (flags in `bootstrap.py`, adjusted p-values in the script; the library one is `holm_adjusted_pvalues`).
* The original scripts in `experiments/` were left untouched because they produced the paper's numbers.

## 3. Synthetic validation (`experiments/run_meta_metric_synthetic_validation.py`)

Suites are simulated so that fault detection depends on a hidden quality *and* on size; adequacy metrics of known quality are built (good / medium / weak / noise / **size-only** / inverted / saturated / tiny-scale noise). 300 replicates per scenario, three scenarios. Full tables: `experiments/outputs/meta_metric_synthetic_validation.md`.

Headline (scenario "real_like": n = 100, two sizes - the shape of the real data):

| meta-metric | ranks good>medium>weak>noise correctly | beats size-only metric | false positive on size-only metric | verdict |
|---|---:|---:|---:|---|
| `partial_kendall` | 98% | 97% | 3% | robust |
| `fixed_size_kendall` | 98% | 97% | 3% | robust |
| `partial_spearman` | 97% | 96% | 5% | robust |
| `kendall_tau` / `spearman_rho` / `pearson_r` | 100% | 65-67% | **100%** | **fooled by size** |
| `concordance_ratio`, `auc_roc`, `a12_median_split` | 98-100% | 47-67% | 100% | fooled by size |
| `incremental_r2` | 79% | 93% | 5% | unsigned (cannot tell a harmful metric from a good one, which costs it the `inverted` pairs); otherwise not fooled by size |
| `rank_biserial` / `point_biserial` | 89% | 70% | 23% / 48% | see caveat below |
| `logistic_gain` | 63% | 74% | 6% | low power (78%); see caveat below |
| `top10_precision` | 91% | 81% | 17% | noisy |
| `distance_corr`, `mutual_info` | 78-83% | ~59% | 100% / 64% | unsigned; biased upward under noise |
| `selection_regret` | 82% | 77% | 5% | low power (71%) |
| `false_security_rate`, `saturation_rate`, `false_alarm_rate` | 60-76% | ~50% | - | scale-dependent; a noise metric squeezed into [0, 0.1] scores "perfect" on `false_security_rate`; power ~0 |
| `coeff_of_variation` | 50% | 50% | - | blind to quality by construction |

Caveats: (a) the simulation encodes the standard assumption that suite size is a confounder and a metric that only tracks size is worthless - the very assumption Chen et al. dispute; (b) the simulated fault score is a fraction (binomial / 20), so the binary-outcome meta-metrics are evaluated off-purpose; their weak numbers say little about their use on truly dichotomous real faults.

## 4. Real data (`experiments/run_meta_metric_real_data.py`)

Run on `suite_level_meta_evaluation.json` (13 subjects x 100 suites x 12 adequacy metrics, pre-computed by the repo authors; **not** regenerated from the Zenodo packages). Full tables: `experiments/outputs/meta_metric_real_data.md`.

* **The size trap is real.** `C_random` has Kendall tau = 1.00 with suite size on every subject checked, i.e. it is a size proxy. Raw pooled Kendall tau ranks it **#1** against mutation score (+0.468) and against real defects (+0.262, or +0.329 on well-resolved subjects); size-controlled tau puts it at 0.000.
* **Sanity check** (is `C_random` pushed to the bottom?): `incremental_r2` bottom-3 in 92% of cases, `fixed_size_kendall` 69%, `partial_spearman` / `partial_kendall` 65%, `logistic_gain` 62%; raw `kendall_tau`, `pearson_r`, `concordance_ratio`, `point_biserial` only 4-12%.
* **Resolution of the fault vector** (`max_attainable_tau`, real-defect target): tcas 0.94, schedule2 0.95, totinfo 0.97, print_tokens2 0.90, schedule 0.74, grep 0.71, replace 0.69, cvc4 0.69, postgres 0.53, tvm 0.51, **z3 0.24, sqlite 0.14, duckdb 0.00**. Against mutation score the cap is >= 0.69 everywhere (0.94-1.00 on the large systems). Hence two reliable views: mutation score on all 13 subjects, and real defects on the 10 subjects with cap >= 0.5.
* **Adequacy-metric ranking** is the same under both views (table in section 0). Against C_stmt (real defects, Holm-adjusted, 13 subjects): no metric is significantly better except the size proxy C_random (4 subjects, for the wrong reason: raw tau); `C_diff`, `C_hit_diff`, `D_dist`, `D_info`, `C_gain`, `A_comp`, `C_diff_entropy` are significantly *worse* on 2 of 13.
* Heterogeneity across subjects is high for the top metrics (I2 about 85-93%), so pooled values hide large per-subject differences.
* Other data caveats: only 2 suite sizes per subject (limits every size-adjusted statistic); 7 of 13 subjects have at most 2 distinct real-defect values.

## 5. Recommendation

1. **Report a pair, not a single number:** raw `kendall_tau` (comparable with published work) **and** `partial_kendall` (cross-checked with `fixed_size_kendall`) as the size-adjusted headline.
2. **Add `incremental_r2`** as the regression-style check Chen et al. 2020 recommend: "does the metric add anything once size is known?". It is unsigned, so read it with the sign of `partial_kendall`.
3. **Say which size adjustment you used and why**; the literature is split (section 1).
4. **Always print the fault-vector resolution** (`max_attainable_tau`) next to any correlation and exclude subjects whose cap is below about 0.5 from headline numbers.
5. **To compare two metrics:** `paired_delta_tau` with bootstrap CI and Holm correction; **across subjects:** DerSimonian-Laird pooling with I2.
6. **Metamorphic-testing framing:** also report CV (sensitivity) and, when fix commits are available, `fix_location_overlap` - the way `Metamorphic Coverage` is evaluated. These complement, not replace, the fault-based meta-metrics.
7. **Do not use as headline:** `false_security_rate`, `saturation_rate`, `false_alarm_rate` (threshold/scale dependent), `mutual_info` / `distance_corr` (unsigned, biased under noise). Keep `selection_regret` and `top10_precision` as secondary, practitioner-facing views.

Status: one simulation design and one pre-computed dataset. Not final until re-run on new adequacy metrics and on the validated datasets.

## 6. Re-running

```bash
python -m pytest tests/test_meta_metrics.py tests/test_meta_metrics_extra.py
python experiments/run_meta_metric_synthetic_validation.py --replicates 300
python experiments/run_meta_metric_real_data.py            # add --input <new json> for new metrics/datasets
```

New adequacy metrics or validated datasets only need a regenerated suite-level JSON with the same
schema; both scripts write new files and never touch the paper's outputs. Re-check section 0,
section 4 and Recommendation 1 after each such run - a dataset with more suite sizes or higher-resolution
real-defect scores may change the conclusion.
