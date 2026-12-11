# Overnight run — Figure 2 by MR combination, significance over m, metric cost

Written 2026-12-09 15:35:29 +0700. Data: `/home/intekcom/mteval_1/data_duc`.

## Provenance
```
commit: 5aa7b311e7fc2ca5279831b46e915a670c468f6f
dirty files:
 M ../../docs/REGISTRY.md
 M ../../mteval/meta_metrics/__init__.py
 M ../../mteval/meta_metrics/binary_outcome/__init__.py
 M ../../mteval/metrics/baselines/__init__.py
 M ../../mteval/metrics/baselines/c_random.py
 M ../../mteval/metrics/coverage/__init__.py
 M ../../mteval/metrics/coverage/c_branch.py
 M ../../mteval/metrics/fault/__init__.py
 M ../../tests/metrics/test_metrics.py
?? ../../../CHANGES_TV1.md
?? ./
?? ../../mteval/meta_metrics/binary_outcome/per_fault.py
?? ../../mteval/metrics/baselines/c_size.py
?? ../../mteval/metrics/coverage/mt_coverage_suite.py
?? ../../mteval/metrics/fault/ms_mt_rel_strict.py
?? ../../tests/metrics/test_tv1_final.py
?? ../../../overnight_run.zip
python: Python 3.12.13
host: localhost.localdomain  cpus: 16
n_combo: 50
metrics: C_random C_line C_branch C_func MC_line MC_branch MC_func MC_perMR BCMD SCMD C_hit_diff BFHD SFHD MTcov_suite TD_levenshtein TD_lexical TD_tfidf TSDm A_kMR2_line
```

## Suites
k = 100, 50 suites per MR combination per seed, seeds [42, 1337, 2026] (m < Ms; m = Ms reused from the main run).

| subject | suites |
|---|---|
| tcas | 900 |
| totinfo | 900 |
| replace | 900 |
| schedule | 900 |
| schedule2 | 900 |
| print_tokens | 900 |
| print_tokens2 | 900 |
| grep | 9300 |
| sqlite | 9300 |
| duckdb | 9300 |
| z3 | 900 |


## 1. Cost per metric (k = 100, m = Ms, 20 suites per subject)

Mean over subjects; `max` = the slowest / most memory-hungry subject.

| metric | warm_ms | warm_ms_max | cold_s | cold_s_max | peak_mb | peak_mb_max | errors |
|---|---|---|---|---|---|---|---|
| D_exec | 258.01 | 656.18 | 0.25 | 0.69 | 108.29 | 290.10 | 0 |
| D_dist | 245.81 | 602.51 | 0.22 | 0.59 | 56.81 | 152.20 | 0 |
| A_kMR1_line | 137.80 | 401.88 | 0.16 | 0.51 | 41.32 | 110.59 | 0 |
| A_kMR1_branch | 127.72 | 508.06 | 0.13 | 0.48 | 49.73 | 194.41 | 0 |
| C_sub | 123.33 | 326.51 | 0.11 | 0.28 | 19.00 | 50.76 | 0 |
| C_kMR1_branch | 121.73 | 465.07 | 0.13 | 0.48 | 49.74 | 194.42 | 0 |
| C_kMR1_line | 116.81 | 323.49 | 0.12 | 0.34 | 41.32 | 110.59 | 0 |
| A_comp | 103.92 | 261.08 | 0.11 | 0.22 | 18.99 | 50.76 | 0 |
| TSDm | 95.03 | 238.66 | 0.10 | 0.23 | 0.40 | 0.59 | 0 |
| C_diff_entropy | 77.89 | 240.43 | 0.07 | 0.21 | 18.99 | 50.73 | 0 |
| C_diff | 70.05 | 208.63 | 0.08 | 0.26 | 19.00 | 50.75 | 0 |
| A_kMR3_line | 69.18 | 205.59 | 0.08 | 0.23 | 12.93 | 34.29 | 0 |
| C_common | 68.98 | 201.84 | 0.05 | 0.12 | 18.99 | 50.72 | 0 |
| C_hit_diff | 68.89 | 201.06 | 0.07 | 0.19 | 15.88 | 42.38 | 0 |
| A_kMR2_line | 68.60 | 201.39 | 0.07 | 0.22 | 12.92 | 34.29 | 0 |
| C_gain | 67.27 | 191.63 | 0.08 | 0.25 | 19.00 | 50.77 | 0 |
| C_kMR2_line | 66.63 | 192.69 | 0.07 | 0.21 | 12.93 | 34.29 | 0 |
| C_line | 66.05 | 184.97 | 0.07 | 0.22 | 19.00 | 50.78 | 0 |
| C_kMR3_line | 65.74 | 187.04 | 0.07 | 0.23 | 12.93 | 34.29 | 0 |
| C_pair | 64.48 | 178.42 | 0.08 | 0.26 | 19.00 | 50.75 | 0 |
| MC_line | 60.81 | 157.32 | 0.05 | 0.11 | 18.99 | 50.75 | 0 |
| MTcov_suite | 59.46 | 150.43 | 0.06 | 0.14 | 19.00 | 50.75 | 0 |
| MTcov | 58.59 | 147.96 | 0.05 | 0.13 | 19.00 | 50.72 | 0 |
| MC_pairmean | 58.20 | 146.01 | 0.05 | 0.12 | 19.00 | 50.78 | 0 |
| MC_perMR | 57.88 | 145.22 | 0.07 | 0.20 | 18.99 | 50.75 | 0 |
| A_kMR2_branch | 48.29 | 176.36 | 0.06 | 0.23 | 9.20 | 35.48 | 0 |
| MR_div | 45.69 | 130.50 | 0.06 | 0.20 | 39.35 | 112.01 | 0 |
| C_branch | 45.44 | 162.40 | 0.06 | 0.24 | 18.00 | 70.20 | 0 |
| A_kMR3_branch | 41.92 | 146.03 | 0.04 | 0.12 | 9.22 | 35.48 | 0 |
| C_kMR3_branch | 41.18 | 142.35 | 0.04 | 0.15 | 9.20 | 35.48 | 0 |
| C_kMR2_branch | 37.66 | 125.08 | 0.04 | 0.14 | 9.21 | 35.48 | 0 |
| D_info | 36.72 | 85.27 | 0.04 | 0.08 | 7.41 | 19.65 | 0 |
| MC_branch | 35.83 | 113.63 | 0.05 | 0.16 | 18.00 | 70.20 | 0 |
| A_kMR1_func | 16.69 | 39.61 | 0.03 | 0.10 | 7.60 | 33.15 | 0 |
| C_kMR1_func | 16.66 | 40.09 | 0.02 | 0.04 | 7.61 | 33.16 | 0 |
| C_func | 13.21 | 25.20 | 0.01 | 0.03 | 2.80 | 11.98 | 0 |
| C_kMR2_func | 13.19 | 24.06 | 0.01 | 0.02 | 1.49 | 6.14 | 0 |
| A_kMR3_func | 13.09 | 23.41 | 0.01 | 0.02 | 1.49 | 6.14 | 0 |
| C_kMR3_func | 12.95 | 22.35 | 0.01 | 0.03 | 1.49 | 6.14 | 0 |
| MC_func | 12.82 | 23.64 | 0.01 | 0.03 | 2.81 | 12.01 | 0 |
| A_kMR2_func | 12.80 | 22.81 | 0.01 | 0.02 | 1.49 | 6.14 | 0 |
| SFMD | 0.01 | 0.01 | 11.61 | 30.84 | 96.82 | 228.75 | 0 |
| SFHD | 0.01 | 0.01 | 5.83 | 15.57 | 63.19 | 152.96 | 0 |
| BFMD | 0.01 | 0.01 | 14.21 | 53.64 | 95.54 | 228.62 | 0 |
| BFHD | 0.01 | 0.01 | 6.24 | 20.52 | 62.65 | 152.68 | 0 |
| ED_weighted | 0.00 | 0.01 | 11.37 | 31.80 | 64.56 | 152.53 | 0 |
| C_random | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 |
| ED_jaccard | 0.00 | 0.00 | 4.66 | 11.91 | 32.32 | 76.69 | 0 |
| BCMD | 0.00 | 0.00 | 1.64 | 5.06 | 19.96 | 47.73 | 0 |
| ED_cosine | 0.00 | 0.00 | 7.97 | 22.62 | 64.58 | 152.56 | 0 |
| SCMD | 0.00 | 0.00 | 3.75 | 8.72 | 32.25 | 76.69 | 0 |
| C_size | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 |
| ED_cosine_max | 0.00 | 0.00 | 8.08 | 20.09 | 64.59 | 152.54 | 0 |
| TD_levenshtein | 0.00 | 0.00 | 0.00 | 0.00 | 0.16 | 0.23 | 0 |
| ED_weighted_max | 0.00 | 0.00 | 11.56 | 30.59 | 64.57 | 152.53 | 0 |
| ED_jaccard_max | 0.00 | 0.00 | 4.35 | 10.99 | 32.32 | 76.69 | 0 |
| TD_tfidf | 0.00 | 0.00 | 0.01 | 0.03 | 0.09 | 0.12 | 0 |
| TD_lexical | 0.00 | 0.00 | 0.00 | 0.01 | 0.09 | 0.11 | 0 |
| ED_edit | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 |
| ED_edit_max | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 |


Subject load:

| subject | load_s | max_rss_mb |
|---|---|---|
| duckdb | 3.8 | 1878.8 |
| replace | 0.1 | 202.6 |
| sqlite | 7.4 | 3270.6 |
| tcas | 0.2 | 197.5 |
| totinfo | 0.1 | 168.5 |


## 2. Figure 2 data — source `combo`

Median τ_b over MR combinations, mean over subjects with the same Ms (per-subject values and IQR: `meta/fig2_combo_summary_*.csv`).

**Ms = 3** (3 subjects; mean suites per combination: 150 at m < Ms)

| metric | m=1 | m=2 | m=3 |
|---|---|---|---|
| C_random | 0.034 | -0.010 | -0.002 |
| C_line | 0.081 | 0.132 | 0.091 |
| C_branch | -0.006 | 0.078 | 0.101 |
| MC_line | 0.273 | 0.196 | 0.114 |
| MC_branch | 0.261 | 0.230 | 0.153 |
| SCMD | 0.022 | -0.008 | -0.024 |
| C_hit_diff | 0.250 | 0.236 | 0.222 |
| BFHD | 0.033 | 0.077 | 0.085 |
| SFHD | 0.012 | 0.054 | 0.041 |
| MTcov_suite | 0.081 | 0.127 | 0.070 |
| TD_levenshtein | -0.025 | -0.074 | -0.001 |
| TSDm | -0.001 | 0.084 | 0.005 |


**Ms = 6** (2 subjects; mean suites per combination: 150 at m < Ms)

| metric | m=1 | m=2 | m=3 | m=4 | m=5 | m=6 |
|---|---|---|---|---|---|---|
| C_random | -0.006 | -0.009 | -0.002 | -0.008 | 0.034 | -0.016 |
| C_line | 0.233 | 0.247 | 0.201 | 0.216 | 0.189 | 0.163 |
| C_branch | 0.246 | 0.229 | 0.184 | 0.206 | 0.183 | 0.164 |
| MC_line | 0.294 | 0.302 | 0.305 | 0.301 | 0.308 | 0.288 |
| MC_branch | 0.272 | 0.291 | 0.297 | 0.283 | 0.299 | 0.277 |
| SCMD | 0.127 | 0.123 | 0.158 | 0.157 | 0.134 | 0.138 |
| C_hit_diff | 0.242 | 0.278 | 0.251 | 0.249 | 0.232 | 0.216 |
| BFHD | 0.069 | 0.088 | 0.071 | 0.080 | 0.039 | 0.073 |
| SFHD | 0.061 | 0.082 | 0.075 | 0.071 | 0.042 | 0.070 |
| MTcov_suite | 0.233 | 0.249 | 0.248 | 0.273 | 0.248 | 0.248 |
| TD_levenshtein | — | — | — | — | — | — |
| TSDm | — | — | — | — | — | — |


Δτ vs C_line significant after Holm (within subject, over all m × metric), source `combo`: 0 of 375 tests (positive: 0, negative: 0)

_(none)_


## 4. Failures and warnings

- none

## 5. Files

- `meta_paper5/fig3_rq2_trend_combo.png`
- `meta_paper5/fig2_combo_combo.csv`
- `meta_paper5/fig2_combo_summary_combo.csv`
- `meta_paper5/fig2_delta_combo.csv`
