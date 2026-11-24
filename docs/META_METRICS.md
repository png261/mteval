# Meta-metrics: judging the adequacy metrics

A **meta-metric** answers one question about an adequacy metric (C_stmt, C_diff, ...):
*do suites that the metric scores higher really detect more faults?*
Input is, per suite: the metric score, the fault-detection result (mutation score or real-defect
score) and the suite size. Implementation: [`mteval/meta_analysis/meta_metrics.py`](../mteval/meta_analysis/meta_metrics.py)
(registry `META_METRICS`, entry point `evaluate_all`). Tests: `tests/test_meta_metrics.py`.

## 1. Catalogue (17 in the registry + 3 comparison/pooling tools)

| meta-metric | group | measures | in literature? |
|---|---|---|---|
| `kendall_tau` | association | rank agreement of score and faults, tie-corrected | Yes - standard for coverage-vs-effectiveness studies |
| `spearman_rho` | association | rank correlation | Yes |
| `pearson_r` | association | linear correlation | Yes |
| `distance_corr` | association | any dependence, unsigned | Statistics literature; not a test-adequacy convention |
| `mutual_info` | association | information shared, unsigned | Same |
| `partial_spearman` | size control | rank correlation after removing size | Yes (size control is the central theme, see below) |
| `partial_kendall` | size control | Kendall partial correlation given size | Yes (same idea) |
| `fixed_size_kendall` | size control | Kendall inside equal-size groups, averaged | Yes ("fixed-size suites" design) |
| `concordance_ratio` | decision | P(better score -> not worse faults) | Project-specific |
| `a12_median_split` | decision | Vargha-Delaney A12, top vs bottom half | A12 is standard in SE; the median split is project-specific |
| `auc_roc` | decision | score as a detector of above-median suites | Standard statistic; this use is new here |
| `top10_precision` | decision | overlap of metric top-10% and fault top-10% | Project-specific |
| `selection_regret` | decision | faults lost by picking the max-score suite | Project-specific |
| `false_security_rate` | diagnostic | suites scoring >= 0.8 that catch nothing | Project-specific (fixed threshold) |
| `saturation_rate` | diagnostic | suites scoring >= 0.99 that still miss faults | Project-specific (fixed threshold) |
| `false_alarm_rate` | diagnostic | low-score suites that reach max faults | Project-specific |
| `coeff_of_variation` | dispersion | spread of scores, ignores faults | Descriptive only |

Comparison / pooling (not per-metric): `paired_delta_tau` (+ bootstrap CI), `holm_adjusted_pvalues`,
and `dersimonian_laird_meta_analysis` (already in the package) for pooling across subjects.

**Literature status - read before citing.** Checked by web search: the papers below exist and their
central theme is separating suite size from coverage/mutation score. I did **not** confirm which
exact statistic each paper reports; read the PDFs before writing "paper X used Kendall".

- Inozemtseva & Holmes, *Coverage Is Not Strongly Correlated with Test Suite Effectiveness*, ICSE 2014
  ([PDF](https://cs.ubc.ca/~rtholmes/papers/icse_2014_inozemtseva.pdf)): effectiveness vs size alone, vs coverage ignoring size, vs coverage controlling for size.
- Papadakis et al., *Are Mutation Scores Correlated with Real Fault Detection?*, ICSE 2018
  ([abstract](https://orbilu.uni.lu/handle/10993/34950)): correlations become weak once suite size is controlled; also compares top-ranked suites with random same-size suites.
- Namin & Andrews, *The Influence of Size and Coverage on Test Suite Effectiveness*, ISSTA 2009: size and coverage each matter; relation is non-linear; uses fixed-size random suites.
- Still to read and add: Gopinath et al. (ICSE 2014), Chekam et al. (ICSE 2017), Just et al. (FSE 2014), and the Metamorphic Coverage paper.

Not implemented yet (appear in the literature): logistic/linear regression of effectiveness on size + coverage, coupling between mutants and real faults.

## 2. Synthetic validation (`experiments/run_meta_metric_synthetic_validation.py`)

Suites are simulated so that real fault detection depends on a hidden quality *and* on size; adequacy
metrics of known quality are built (good / medium / weak / noise / **size-only** / inverted / saturated /
tiny-scale noise). 300 replicates per scenario. Full tables: `experiments/outputs/meta_metric_synthetic_validation.md`.

Headline (scenario "real_like": n=100, two sizes - the shape of the real data):

| meta-metric | ranks good>medium>weak>noise correctly | beats size-only metric | false positive on size-only metric | verdict |
|---|---:|---:|---:|---|
| `partial_kendall` | 98% | 97% | 3% | robust |
| `fixed_size_kendall` | 98% | 97% | 3% | robust |
| `partial_spearman` | 97% | 96% | 5% | robust |
| `kendall_tau` / `spearman_rho` / `pearson_r` | 100% | 65-67% | **100%** | **fooled by size** |
| `concordance_ratio`, `auc_roc`, `a12_median_split` | 98-100% | 47-67% | 100% | fooled by size |
| `top10_precision` | 91% | 81% | 17% | noisy |
| `distance_corr`, `mutual_info` | 78-83% | ~59% | 100% / 64% | unsigned: cannot tell a harmful metric from a good one; biased upward under noise |
| `selection_regret` | 82% | 77% | 5% | low power (71%) |
| `false_security_rate`, `saturation_rate`, `false_alarm_rate` | 60-76% | ~50% | - | scale-dependent; **a noise metric squeezed into [0,0.1] scores "perfect" on false_security_rate**; power ~0 |
| `coeff_of_variation` | 50% | 50% | - | blind to quality by construction |

Caveat: the simulation encodes the standard assumption that suite size is a confounder and that a
metric which only tracks size is worthless. If that assumption is rejected, the ranking above changes.

## 3. Real data (`experiments/run_meta_metric_real_data.py`)

Run on `suite_level_meta_evaluation.json` (13 subjects x 100 suites x 12 metrics). Full tables:
`experiments/outputs/meta_metric_real_data.md`.

* **The size trap is real, not just simulated.** `C_random` (the "random baseline") has Kendall tau = 1.00 with suite size on every subject checked, i.e. it is a size proxy. Raw pooled Kendall tau ranks it **#1** (+0.262) among the 12 metrics; size-controlled tau puts it at 0.000.
* **Sanity check:** with `C_random` expected near the bottom, `partial_kendall` / `fixed_size_kendall` / `partial_spearman` place it in the bottom 3 in ~65-69% of cases; raw `kendall_tau`, `pearson_r`, `concordance_ratio` in only 4-8%.
* After size control every adequacy metric is weak (pooled partial tau <= +0.11; C_stmt/C_branch best, C_diff ~ 0.01). No metric except the size proxy `C_random` (significantly "better" on 4 subjects, for the wrong reason: raw tau) is significantly better than C_stmt on any subject; C_diff, D_dist, D_info, C_gain, A_comp are significantly *worse* on 2 of 13. This is an observation about this dataset, not yet a conclusion about the metrics (see data caveats).
* **Data caveats** (relevant to the dataset-validation group): only 2 suite sizes per subject; real-defect score has <= 2 distinct values on 7 of 13 subjects and a single value on `duckdb` (every meta-metric is neutral there); heterogeneity across subjects is high (I2 ~85% for the best metrics).

## 4. Recommendation

1. **Primary meta-metric: size-controlled Kendall tau** - `partial_kendall`, cross-checked with `fixed_size_kendall` (their induced rankings of the 12 metrics agree 0.76-0.84 with `partial_kendall`). Rationale: it is the only family that stays unfooled by size in both simulation and real data, keeps full power, and matches the size-control methodology of the literature above.
2. **Always report raw `kendall_tau` next to it**, for comparability with published numbers - never alone, since it ranked a size proxy first.
3. **To compare two metrics:** `paired_delta_tau` with bootstrap CI and Holm correction; **across subjects:** DerSimonian-Laird pooling, reporting I2.
4. **Do not use as headline:** `false_security_rate`, `saturation_rate`, `false_alarm_rate` (threshold/scale dependent), `coeff_of_variation` (ignores faults), `mutual_info` / `distance_corr` (unsigned, biased). Keep `selection_regret` and `top10_precision` as secondary, practitioner-facing views only.

## 5. Re-running

```bash
python -m pytest tests/test_meta_metrics.py
python experiments/run_meta_metric_synthetic_validation.py --replicates 300
python experiments/run_meta_metric_real_data.py            # add --input <new json> for new metrics/datasets
```

New adequacy metrics or validated datasets only need a regenerated suite-level JSON with the same
schema; both scripts write new files and never touch the paper's outputs. Re-check section 3 and
Recommendation 1 after each such run - a new dataset with more suite sizes may change the conclusion.
