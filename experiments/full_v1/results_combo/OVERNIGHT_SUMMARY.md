# Overnight run — Figure 2 by MR combination, significance over m, metric cost

Written 2026-12-09 02:43:18 +0700. Data: `/home/intekcom/mteval_1/data_duc`.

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
| D_exec | 330.48 | 2286.49 | 0.29 | 1.91 | 141.82 | 1003.84 | 0 |
| D_dist | 308.03 | 2093.40 | 0.32 | 2.34 | 74.39 | 526.54 | 0 |
| A_kMR1_branch | 194.72 | 1448.45 | 0.24 | 1.91 | 79.20 | 617.70 | 0 |
| C_kMR1_branch | 171.04 | 1219.55 | 0.17 | 1.20 | 79.21 | 617.74 | 0 |
| C_sub | 149.40 | 839.85 | 0.13 | 0.72 | 24.86 | 175.53 | 0 |
| A_kMR1_line | 147.37 | 833.35 | 0.16 | 0.86 | 54.09 | 382.63 | 0 |
| C_kMR1_line | 142.67 | 887.66 | 0.14 | 0.83 | 54.10 | 382.61 | 0 |
| A_comp | 122.15 | 662.75 | 0.16 | 1.07 | 24.85 | 175.50 | 0 |
| TSDm | 106.07 | 238.66 | 0.11 | 0.23 | 0.53 | 0.82 | 0 |
| C_diff_entropy | 86.68 | 469.04 | 0.08 | 0.47 | 24.86 | 175.56 | 0 |
| C_gain | 86.20 | 517.60 | 0.08 | 0.35 | 24.86 | 175.55 | 0 |
| C_pair | 74.77 | 405.92 | 0.08 | 0.42 | 24.86 | 175.52 | 0 |
| C_common | 73.50 | 370.52 | 0.06 | 0.31 | 24.86 | 175.56 | 0 |
| C_diff | 73.40 | 362.97 | 0.08 | 0.35 | 24.86 | 175.53 | 0 |
| C_line | 73.05 | 378.95 | 0.07 | 0.32 | 24.86 | 175.55 | 0 |
| A_kMR2_line | 72.27 | 354.35 | 0.09 | 0.49 | 17.11 | 117.88 | 0 |
| C_hit_diff | 71.84 | 352.09 | 0.08 | 0.47 | 20.78 | 146.56 | 0 |
| C_kMR2_line | 71.28 | 349.57 | 0.07 | 0.35 | 17.13 | 117.87 | 0 |
| A_kMR3_line | 69.75 | 323.56 | 0.08 | 0.43 | 17.13 | 117.88 | 0 |
| C_kMR3_line | 68.30 | 322.87 | 0.07 | 0.31 | 17.12 | 117.87 | 0 |
| C_branch | 53.96 | 316.77 | 0.06 | 0.28 | 28.64 | 223.02 | 0 |
| A_kMR2_branch | 51.71 | 274.80 | 0.05 | 0.23 | 14.84 | 112.36 | 0 |
| MC_line | 51.65 | 170.54 | 0.05 | 0.18 | 24.86 | 175.51 | 0 |
| MC_pairmean | 50.98 | 174.16 | 0.05 | 0.17 | 24.87 | 175.54 | 0 |
| MTcov_suite | 50.88 | 168.67 | 0.05 | 0.17 | 24.86 | 175.52 | 0 |
| MTcov | 50.73 | 169.67 | 0.05 | 0.17 | 24.90 | 175.55 | 0 |
| MC_perMR | 50.40 | 169.15 | 0.06 | 0.20 | 24.86 | 175.52 | 0 |
| A_kMR3_branch | 48.86 | 274.81 | 0.06 | 0.36 | 14.85 | 112.36 | 0 |
| C_kMR3_branch | 48.56 | 275.51 | 0.05 | 0.25 | 14.85 | 112.35 | 0 |
| C_kMR2_branch | 45.08 | 254.20 | 0.04 | 0.23 | 14.84 | 112.35 | 0 |
| D_info | 43.53 | 242.27 | 0.04 | 0.24 | 9.67 | 67.88 | 0 |
| MC_branch | 36.14 | 168.70 | 0.04 | 0.19 | 28.65 | 223.01 | 0 |
| MR_div | 21.35 | 130.50 | 0.03 | 0.20 | 20.76 | 112.01 | 0 |
| A_kMR1_func | 16.15 | 47.99 | 0.02 | 0.10 | 7.57 | 44.48 | 0 |
| C_kMR1_func | 16.13 | 47.04 | 0.02 | 0.05 | 7.57 | 44.46 | 0 |
| C_kMR2_func | 12.62 | 27.40 | 0.01 | 0.03 | 1.49 | 8.20 | 0 |
| C_func | 12.56 | 29.10 | 0.01 | 0.05 | 2.79 | 16.06 | 0 |
| A_kMR3_func | 12.53 | 27.38 | 0.01 | 0.03 | 1.49 | 8.20 | 0 |
| C_kMR3_func | 12.47 | 27.02 | 0.01 | 0.03 | 1.49 | 8.20 | 0 |
| A_kMR2_func | 12.36 | 26.75 | 0.01 | 0.03 | 1.49 | 8.20 | 0 |
| MC_func | 12.07 | 25.75 | 0.01 | 0.03 | 2.80 | 16.08 | 0 |
| SFMD | 0.01 | 0.01 | 6.76 | 30.84 | 94.59 | 228.88 | 0 |
| SFHD | 0.01 | 0.01 | 3.77 | 15.57 | 53.82 | 152.96 | 0 |
| BFHD | 0.01 | 0.01 | 5.54 | 24.16 | 52.63 | 152.99 | 0 |
| BFMD | 0.01 | 0.01 | 13.99 | 76.74 | 90.66 | 228.90 | 0 |
| ED_weighted | 0.00 | 0.01 | 8.45 | 31.80 | 63.10 | 152.65 | 0 |
| C_random | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 |
| ED_jaccard | 0.00 | 0.00 | 3.43 | 11.91 | 30.47 | 76.69 | 0 |
| BCMD | 0.00 | 0.00 | 1.45 | 5.06 | 18.93 | 47.73 | 0 |
| ED_cosine | 0.00 | 0.00 | 6.16 | 22.62 | 63.13 | 152.65 | 0 |
| SCMD | 0.00 | 0.00 | 2.65 | 8.72 | 30.37 | 76.69 | 0 |
| C_size | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 |
| ED_cosine_max | 0.00 | 0.00 | 5.99 | 20.09 | 63.13 | 152.63 | 0 |
| TD_levenshtein | 0.00 | 0.00 | 0.00 | 0.00 | 0.18 | 0.26 | 0 |
| TD_tfidf | 0.00 | 0.00 | 0.02 | 0.04 | 0.14 | 0.26 | 0 |
| ED_jaccard_max | 0.00 | 0.00 | 3.25 | 10.99 | 30.48 | 76.69 | 0 |
| ED_weighted_max | 0.00 | 0.00 | 8.41 | 30.59 | 63.11 | 152.64 | 0 |
| TD_lexical | 0.00 | 0.00 | 0.00 | 0.01 | 0.14 | 0.26 | 0 |
| ED_edit | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 |
| ED_edit_max | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0 |


Subject load:

| subject | load_s | max_rss_mb |
|---|---|---|
| duckdb | 3.8 | 1878.8 |
| grep | 0.3 | 523.8 |
| print_tokens | 0.4 | 249.8 |
| print_tokens2 | 0.4 | 253.2 |
| replace | 0.1 | 202.6 |
| schedule | 0.3 | 231.9 |
| schedule2 | 0.3 | 232.0 |
| sqlite | 7.4 | 3270.6 |
| tcas | 0.2 | 197.5 |
| totinfo | 0.1 | 168.5 |
| z3 | 0.6 | 1374.7 |


## 2. Figure 2 data — source `combo`

Median τ_b over MR combinations, mean over subjects with the same Ms (per-subject values and IQR: `meta/fig2_combo_summary_*.csv`).

**Ms = 3** (8 subjects; mean suites per combination: 150 at m < Ms)

| metric | m=1 | m=2 | m=3 |
|---|---|---|---|
| C_random | 0.012 | -0.010 | -0.012 |
| C_line | 0.046 | 0.080 | 0.066 |
| C_branch | 0.056 | 0.072 | 0.101 |
| MC_line | 0.138 | 0.118 | 0.103 |
| MC_branch | 0.153 | 0.150 | 0.110 |
| SCMD | 0.035 | 0.031 | 0.043 |
| C_hit_diff | 0.139 | 0.143 | 0.133 |
| BFHD | 0.080 | 0.086 | 0.100 |
| SFHD | 0.070 | 0.071 | 0.083 |
| MTcov_suite | 0.046 | 0.102 | 0.104 |
| TD_levenshtein | 0.020 | -0.019 | -0.009 |
| TSDm | 0.012 | 0.049 | 0.016 |


**Ms = 6** (3 subjects; mean suites per combination: 150 at m < Ms)

| metric | m=1 | m=2 | m=3 | m=4 | m=5 | m=6 |
|---|---|---|---|---|---|---|
| C_random | -0.007 | 0.002 | -0.005 | -0.012 | 0.027 | -0.031 |
| C_line | 0.171 | 0.182 | 0.144 | 0.156 | 0.130 | 0.123 |
| C_branch | 0.179 | 0.172 | 0.129 | 0.152 | 0.125 | 0.129 |
| MC_line | 0.233 | 0.253 | 0.276 | 0.291 | 0.293 | 0.272 |
| MC_branch | 0.200 | 0.246 | 0.266 | 0.259 | 0.273 | 0.286 |
| SCMD | 0.077 | 0.074 | 0.077 | 0.080 | 0.056 | 0.062 |
| C_hit_diff | 0.175 | 0.227 | 0.222 | 0.251 | 0.248 | 0.224 |
| BFHD | 0.088 | 0.112 | 0.053 | 0.022 | -0.009 | 0.038 |
| SFHD | 0.088 | 0.108 | 0.051 | 0.014 | -0.009 | 0.036 |
| MTcov_suite | 0.171 | 0.194 | 0.199 | 0.214 | 0.183 | 0.214 |
| TD_levenshtein | — | — | — | — | — | — |
| TSDm | — | — | — | — | — | — |


Δτ vs C_line significant after Holm (within subject, over all m × metric), source `combo`: 0 of 887 tests (positive: 0, negative: 0)

_(none)_


## 2. Figure 2 data — source `main`

Median τ_b over MR combinations, mean over subjects with the same Ms (per-subject values and IQR: `meta/fig2_combo_summary_*.csv`).

**Ms = 3** (8 subjects; mean suites per combination: 100 at m < Ms)

| metric | m=1 | m=2 | m=3 |
|---|---|---|---|
| C_random | 0.024 | 0.010 | -0.012 |
| C_line | 0.092 | 0.064 | 0.066 |
| C_branch | 0.072 | 0.090 | 0.101 |
| MC_line | 0.175 | 0.127 | 0.103 |
| MC_branch | 0.183 | 0.142 | 0.110 |
| SCMD | 0.009 | 0.068 | 0.043 |
| C_hit_diff | 0.175 | 0.120 | 0.133 |
| BFHD | 0.089 | 0.113 | 0.100 |
| SFHD | 0.085 | 0.093 | 0.083 |
| MTcov_suite | 0.092 | 0.082 | 0.104 |
| TD_levenshtein | -0.011 | -0.056 | -0.009 |
| TSDm | -0.023 | -0.006 | 0.016 |


**Ms = 6** (3 subjects; mean suites per combination: 31 at m < Ms)

| metric | m=1 | m=2 | m=3 | m=4 | m=5 | m=6 |
|---|---|---|---|---|---|---|
| C_random | -0.015 | 0.020 | -0.005 | 0.031 | 0.028 | -0.031 |
| C_line | 0.202 | 0.194 | 0.168 | 0.178 | 0.137 | 0.123 |
| C_branch | 0.180 | 0.207 | 0.147 | 0.178 | 0.118 | 0.129 |
| MC_line | 0.285 | 0.299 | 0.318 | 0.275 | 0.285 | 0.272 |
| MC_branch | 0.237 | 0.276 | 0.282 | 0.263 | 0.273 | 0.286 |
| SCMD | 0.058 | 0.069 | 0.087 | 0.034 | 0.077 | 0.062 |
| C_hit_diff | 0.219 | 0.225 | 0.242 | 0.265 | 0.231 | 0.224 |
| BFHD | 0.090 | 0.099 | 0.134 | 0.048 | 0.055 | 0.038 |
| SFHD | 0.096 | 0.105 | 0.121 | 0.033 | 0.044 | 0.036 |
| MTcov_suite | 0.202 | 0.248 | 0.201 | 0.191 | 0.209 | 0.214 |
| TD_levenshtein | — | — | — | — | — | — |
| TSDm | — | — | — | — | — | — |


Δτ vs C_line significant after Holm (within subject, over all m × metric), source `main`: 0 of 1723 tests (positive: 0, negative: 0)

_(none)_


## 3. Check: combo design vs main-run suites

Spearman of per-(subject, m, metric) medians: 0.925 over 994 cells; mean |difference| 0.021.

## 4. Failures and warnings

- none

## 5. Files

- `meta/fig3_rq2_trend_combo.png`
- `meta/fig3_rq2_trend_main.png`
- `meta/fig2_combo_combo.csv`
- `meta/fig2_combo_main.csv`
- `meta/fig2_combo_summary_combo.csv`
- `meta/fig2_combo_summary_main.csv`
- `meta/fig2_delta_combo.csv`
- `meta/fig2_delta_main.csv`
