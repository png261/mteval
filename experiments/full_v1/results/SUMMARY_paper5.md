# Full v1 experiment — summary for the result report

## 1. Provenance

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
python: Python 3.12.13
host: localhost.localdomain  cpus: 16
```
- Data dir: `/home/intekcom/mteval_1/data_duc`; manifest copy: `present`
- Key packages: `numpy==2.5.5`, `pandas==3.1.2`, `RapidFuzz==3.14.7`, `scipy==1.18.1`, `statsmodels==0.15.0`
- Summary written: 2026-12-09 15:34:03 +0700

## 2. Dataset (published v1 packages, as used)

| subject | MRs | pairs | valid | min valid/MR | source ids | mutants (run) | population | killed | killed strict | faults | faults detectable |
|---|---|---|---|---|---|---|---|---|---|---|---|
| tcas | 3 | 4089 | 4082 | 1056 | yes | 87 | 87 | 49 | 49 | 41 | 38 |
| totinfo | 3 | 1463 | 1459 | 430 | yes | 221 | 221 | 89 | 89 | 23 | 11 |
| replace | 3 | 3007 | 2997 | 549 | yes | 303 | 303 | 121 | 121 | 32 | 7 |
| sqlite | 6 | 6000 | 6000 | 1000 | no | 19328 | 19361 | 960 | 732 | 83 | 1 |
| duckdb | 6 | 6000 | 5990 | 990 | no | 14328 | 14363 | 940 | 613 | 0 | 0 |

- `killed strict` = killable mutants for the ground truth MS_mt_rel_strict (kills in crash/timeout cells removed); kill matrices restricted to valid pairs.
- `faults`: SIR seeded versions (`faults/v*.json`, built, strict kills) or SQLite real bugs (`realbugs.json`, status ok); `faults detectable` = detected by at least one valid pair.
- `mutants (run)` = mutants with kill data in `mutants_all.json`; `population` = all mutants Mull generated.

## 3. Experiment setup

- Seeds [42, 1337, 2026], k [25, 50, 100], N = 100 suites per (subject, seed, k, m), m = 1..Ms with all MR combinations used in turn; ⌊k/m⌋ pairs per MR, remainder to random MRs; valid pairs only.
- Ground truth: `MS_mt_rel_strict` (also MS_mt_rel, MS_mt, MS_mt_min); baseline `C_line`.
- Table IV: k = 100, m = Ms, 3 seeds pooled; Δτ by paired bootstrap over suites (B = 1000), Holm per subject; pooled τ: DerSimonian–Laird (Fisher z, approximate for Kendall τ).
- Suites per subject: tcas 2700, totinfo 2700, replace 2700, schedule 2700, schedule2 2700, print_tokens 2700, print_tokens2 2700, grep 5400, sqlite 5400, duckdb 5400, z3 2700
- Adequacy metrics scored (60): `A_comp`, `A_kMR1_branch`, `A_kMR1_func`, `A_kMR1_line`, `A_kMR2_branch`, `A_kMR2_func`, `A_kMR2_line`, `A_kMR3_branch`, `A_kMR3_func`, `A_kMR3_line`, `BCMD`, `BFHD`, `BFMD`, `C_branch`, `C_common`, `C_diff`, `C_diff_entropy`, `C_func`, `C_gain`, `C_hit_diff`, `C_kMR1_branch`, `C_kMR1_func`, `C_kMR1_line`, `C_kMR2_branch`, `C_kMR2_func`, `C_kMR2_line`, `C_kMR3_branch`, `C_kMR3_func`, `C_kMR3_line`, `C_line`, `C_pair`, `C_random`, `C_size`, `C_sub`, `D_dist`, `D_exec`, `D_info`, `ED_cosine`, `ED_cosine_max`, `ED_edit`, `ED_edit_max`, `ED_jaccard`, `ED_jaccard_max`, `ED_weighted`, `ED_weighted_max`, `MC_branch`, `MC_func`, `MC_line`, `MC_pairmean`, `MC_perMR`, `MR_div`, `MTcov`, `MTcov_suite`, `SCMD`, `SFHD`, `SFMD`, `TD_levenshtein`, `TD_lexical`, `TD_tfidf`, `TSDm`

## 4. Runtime

| subject | chunks | start | end | wall (h) | metric CPU (h) | max RSS (GB) | slowest metrics |
|---|---|---|---|---|---|---|---|
| tcas | 27 | 12-08 13:37 | 12-08 13:53 | 0.27 | 0.27 | 0.20 | C_sub 1m, A_comp 1m, TSDm 1m |
| totinfo | 27 | 12-08 13:37 | 12-08 13:56 | 0.31 | 0.31 | 0.17 | TSDm 3m, C_sub 1m, A_comp 1m |
| replace | 27 | 12-08 13:37 | 12-08 13:58 | 0.35 | 0.35 | 0.20 | TSDm 4m, C_sub 1m, A_comp 1m |
| sqlite | 54 | 12-08 13:37 | 12-08 16:54 | 3.29 | 3.22 | 3.24 | D_exec 22m, D_dist 19m, MR_div 11m |
| duckdb | 54 | 12-08 13:37 | 12-08 18:09 | 4.54 | 4.50 | 1.86 | D_exec 26m, D_dist 22m, A_kMR1_branch 15m |

- Total metric CPU time: 8.6 h; wall-clock of the scoring step ≈ 4.5 h (subjects in parallel).

Most expensive metrics (all subjects):

| metric | CPU (h) |
|---|---|
| D_exec | 1.67 |
| D_dist | 1.46 |
| A_kMR1_branch | 0.80 |
| C_kMR1_branch | 0.80 |
| C_sub | 0.79 |
| A_comp | 0.68 |
| A_kMR1_line | 0.68 |
| C_kMR1_line | 0.68 |
| TSDm | 0.43 |
| C_diff_entropy | 0.43 |

- Run log: `run_20261208_133718_full.log`; markers: [('Tue Dec  8 01:37:18 PM +07 2026', ''), ('', 'Tue Dec  8 06:12:31 PM +07 2026')]

## 5. Main results — Table IV (Kendall τ_b vs MS_mt_rel_strict, k = 100, all MRs, 3 seeds pooled)

| metric | tcas | totinfo | replace | sqlite | duckdb | pooled_tau | ci_lo | ci_hi | i2 | n_subjects | pooled_k25 | duplicate_of |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C_hit_diff | 0.076 | 0.128 | 0.473 | 0.090 | 0.282 | 0.217 | 0.058 | 0.365 | 90.190 | 5 | 0.230 |  |
| A_comp | 0.075 | 0.039 | 0.381 | 0.124 | 0.386 | 0.206 | 0.051 | 0.352 | 89.639 | 5 | 0.197 |  |
| MC_branch | 0.168 | -0.104 | 0.403 | 0.117 | 0.367 | 0.196 | 0.010 | 0.370 | 92.770 | 5 | 0.214 |  |
| MC_line | 0.076 | -0.101 | 0.427 | 0.125 | 0.386 | 0.190 | -0.013 | 0.379 | 93.881 | 5 | 0.185 |  |
| C_diff | 0.076 | -0.101 | 0.427 | 0.125 | 0.386 | 0.190 | -0.013 | 0.379 | 93.881 | 5 | 0.185 | MC_line |
| C_diff_entropy | 0.075 | 0.024 | 0.311 | 0.125 | 0.386 | 0.188 | 0.046 | 0.324 | 87.713 | 5 | 0.185 |  |
| MC_func | 0.076 | -0.121 | 0.342 | 0.089 | 0.392 | 0.161 | -0.030 | 0.342 | 93.070 | 5 | 0.141 |  |
| C_gain | 0.022 | -0.163 | 0.315 | 0.143 | 0.429 | 0.156 | -0.058 | 0.356 | 94.416 | 5 | 0.109 |  |
| MC_perMR | 0.075 | -0.103 | 0.255 | 0.246 | 0.272 | 0.151 | 0.008 | 0.288 | 87.611 | 5 | 0.163 |  |
| C_func | — | — | — | 0.088 | 0.192 | 0.140 | 0.038 | 0.240 | 39.893 | 2 | 0.145 |  |
| MTcov_suite | 0.018 | 0.178 | -0.002 | 0.242 | 0.220 | 0.132 | 0.031 | 0.231 | 75.291 | 5 | 0.214 |  |
| MTcov | 0.018 | 0.178 | -0.002 | 0.242 | 0.220 | 0.132 | 0.031 | 0.231 | 75.291 | 5 | 0.214 |  |
| C_sub | 0.076 | -0.050 | 0.204 | 0.103 | 0.317 | 0.132 | 0.008 | 0.252 | 83.451 | 5 | 0.197 |  |
| D_info | 0.049 | 0.207 | 0.112 | 0.051 | 0.188 | 0.122 | 0.056 | 0.187 | 41.341 | 5 | 0.217 |  |
| C_line | — | 0.134 | -0.024 | 0.116 | 0.182 | 0.103 | 0.016 | 0.188 | 57.640 | 4 | 0.143 |  |
| C_branch | 0.048 | 0.176 | -0.022 | 0.120 | 0.179 | 0.101 | 0.024 | 0.176 | 56.086 | 5 | 0.181 |  |
| TD_lexical | — | — | 0.092 | — | — | 0.092 | 0.092 | 0.092 | 0.000 | 1 | -0.031 |  |
| BFHD | 0.041 | 0.091 | 0.132 | 0.151 | 0.040 | 0.091 | 0.041 | 0.141 | 0.000 | 5 | 0.160 |  |
| C_kMR3_func | 0.035 | 0.127 | — | — | — | 0.081 | -0.009 | 0.170 | 20.587 | 2 | -0.073 |  |
| C_kMR3_branch | 0.035 | 0.126 | — | — | — | 0.081 | -0.009 | 0.170 | 20.214 | 2 | -0.073 |  |
| C_kMR3_line | 0.035 | 0.126 | — | — | — | 0.081 | -0.009 | 0.169 | 19.526 | 2 | -0.073 |  |
| SFHD | 0.021 | 0.012 | 0.118 | 0.151 | 0.048 | 0.070 | 0.016 | 0.124 | 12.631 | 5 | 0.145 |  |
| D_exec | -0.022 | 0.097 | -0.005 | 0.065 | 0.209 | 0.069 | -0.012 | 0.150 | 61.509 | 5 | 0.141 |  |
| MR_div | -0.071 | -0.016 | 0.318 | 0.144 | -0.056 | 0.066 | -0.083 | 0.212 | 88.379 | 5 | 0.018 |  |
| ED_jaccard_max | 0.075 | -0.042 | 0.002 | 0.069 | 0.223 | 0.066 | -0.023 | 0.154 | 67.695 | 5 | 0.103 |  |
| SFMD | 0.037 | 0.047 | 0.042 | 0.153 | 0.033 | 0.063 | 0.012 | 0.113 | 0.000 | 5 | 0.119 |  |
| BFMD | 0.041 | 0.048 | 0.041 | 0.149 | 0.032 | 0.063 | 0.012 | 0.113 | 0.000 | 5 | 0.116 |  |
| A_kMR1_branch | 0.048 | 0.176 | -0.022 | -0.015 | 0.100 | 0.058 | -0.016 | 0.130 | 52.009 | 5 | 0.145 |  |
| C_kMR1_branch | 0.048 | 0.176 | -0.022 | -0.015 | 0.100 | 0.058 | -0.016 | 0.130 | 52.009 | 5 | 0.145 | A_kMR1_branch |
| C_pair | — | 0.137 | -0.024 | -0.013 | 0.099 | 0.050 | -0.029 | 0.129 | 48.426 | 4 | 0.100 | C_common |
| C_common | — | 0.137 | -0.024 | -0.013 | 0.099 | 0.050 | -0.029 | 0.129 | 48.426 | 4 | 0.100 |  |
| C_kMR1_line | — | 0.134 | -0.024 | -0.009 | 0.094 | 0.049 | -0.027 | 0.124 | 43.766 | 4 | 0.111 | A_kMR1_line |
| A_kMR1_line | — | 0.134 | -0.024 | -0.009 | 0.094 | 0.049 | -0.027 | 0.124 | 43.766 | 4 | 0.111 |  |
| BCMD | 0.041 | -0.126 | 0.018 | 0.151 | 0.145 | 0.046 | -0.054 | 0.145 | 74.105 | 5 | 0.131 |  |
| ED_weighted_max | 0.075 | -0.052 | 0.010 | 0.068 | 0.114 | 0.043 | -0.014 | 0.100 | 20.443 | 5 | 0.104 |  |
| MC_pairmean | 0.019 | -0.119 | -0.006 | 0.152 | 0.153 | 0.040 | -0.061 | 0.141 | 74.932 | 5 | 0.135 |  |
| SCMD | 0.019 | -0.120 | -0.006 | 0.152 | 0.153 | 0.040 | -0.062 | 0.141 | 75.074 | 5 | 0.135 |  |
| TD_tfidf | — | — | 0.040 | — | — | 0.040 | 0.040 | 0.040 | 0.000 | 1 | -0.027 |  |
| ED_jaccard | 0.025 | -0.116 | -0.033 | 0.153 | 0.152 | 0.037 | -0.067 | 0.139 | 75.930 | 5 | 0.127 |  |
| ED_weighted | 0.025 | -0.085 | -0.047 | 0.156 | 0.107 | 0.032 | -0.058 | 0.120 | 67.491 | 5 | 0.130 |  |
| C_kMR1_func | — | — | — | -0.011 | 0.071 | 0.030 | -0.051 | 0.111 | 1.114 | 2 | 0.106 | A_kMR1_func |
| A_kMR1_func | — | — | — | -0.011 | 0.071 | 0.030 | -0.051 | 0.111 | 1.114 | 2 | 0.106 |  |
| A_kMR3_line | -0.026 | 0.140 | -0.034 | — | — | 0.027 | -0.084 | 0.137 | 65.265 | 3 | 0.072 |  |
| ED_cosine | 0.025 | -0.118 | -0.036 | 0.145 | 0.103 | 0.024 | -0.069 | 0.117 | 70.140 | 5 | 0.105 |  |
| ED_cosine_max | 0.075 | -0.078 | -0.010 | 0.051 | 0.069 | 0.022 | -0.036 | 0.079 | 20.978 | 5 | 0.088 |  |
| A_kMR3_branch | -0.029 | 0.134 | -0.042 | — | — | 0.021 | -0.090 | 0.132 | 65.124 | 3 | 0.114 |  |
| D_dist | 0.049 | 0.088 | -0.043 | -0.014 | 0.010 | 0.018 | -0.033 | 0.069 | 0.000 | 5 | 0.083 |  |
| A_kMR2_line | -0.033 | 0.111 | -0.034 | — | — | 0.015 | -0.079 | 0.109 | 51.667 | 3 | 0.074 |  |
| A_kMR3_func | -0.025 | 0.111 | -0.047 | — | — | 0.013 | -0.084 | 0.110 | 54.441 | 3 | 0.018 |  |
| TSDm | — | 0.048 | -0.023 | — | — | 0.013 | -0.068 | 0.093 | 0.000 | 2 | 0.040 |  |
| A_kMR2_branch | -0.033 | 0.108 | -0.042 | — | — | 0.011 | -0.085 | 0.106 | 53.061 | 3 | 0.116 |  |
| C_kMR2_line | -0.033 | 0.094 | -0.034 | — | — | 0.009 | -0.074 | 0.092 | 38.185 | 3 | 0.021 |  |
| C_kMR2_branch | -0.033 | 0.091 | -0.033 | — | — | 0.008 | -0.073 | 0.089 | 34.576 | 3 | 0.019 |  |
| C_random | 0.025 | -0.032 | 0.022 | 0.021 | -0.052 | -0.003 | -0.054 | 0.048 | 0.000 | 5 | -0.009 |  |
| A_kMR2_func | -0.034 | 0.066 | -0.047 | — | — | -0.005 | -0.075 | 0.065 | 12.547 | 3 | 0.019 |  |
| C_kMR2_func | -0.034 | 0.066 | -0.047 | — | — | -0.005 | -0.075 | 0.065 | 12.547 | 3 | 0.015 |  |
| TD_levenshtein | — | -0.179 | 0.092 | — | — | -0.044 | -0.302 | 0.220 | 90.959 | 2 | -0.067 |  |
| C_size | — | — | — | — | — | — | — | — | — | 0 | — |  |
| ED_edit | — | — | — | — | — | — | — | — | — | 0 | — |  |
| ED_edit_max | — | — | — | — | — | — | — | — | — | 0 | — |  |

**Significantly better than C_line** (Δτ > 0, Holm p < 0.05):
- none

**Significantly worse than C_line:**
- none

Partial τ given C_line (information beyond line coverage), mean over subjects, top 10:

| metric | mean |
|---|---|
| C_hit_diff | 0.187 |
| A_comp | 0.182 |
| MC_branch | 0.171 |
| C_diff_entropy | 0.167 |
| C_diff | 0.164 |
| MC_line | 0.164 |
| MC_perMR | 0.138 |
| MC_func | 0.137 |
| C_gain | 0.133 |
| C_sub | 0.106 |

## 5b. Duplicate metrics (kept in all tables, column duplicate_of)

- `A_kMR1_branch` ≡ `C_kMR1_branch`
- `A_kMR1_func` ≡ `C_kMR1_func`
- `A_kMR1_line` ≡ `C_kMR1_line`
- `C_common` ≡ `C_pair`
- `MC_line` ≡ `C_diff`

Near-duplicates (Spearman ≥ 0.995 on every subject):

| metric_a | metric_b | kind | min_spearman | subjects |
|---|---|---|---|---|
| A_kMR2_branch | A_kMR3_branch | near | 0.997 | 3 |
| A_kMR2_func | A_kMR3_func | near | 0.996 | 3 |
| A_kMR2_func | C_kMR2_func | near | 0.998 | 3 |
| A_kMR2_line | A_kMR3_line | near | 0.997 | 3 |
| BFMD | SFMD | near | 0.995 | 5 |
| C_kMR3_branch | C_kMR3_func | near | 1.000 | 2 |
| C_kMR3_branch | C_kMR3_line | near | 1.000 | 2 |
| C_kMR3_func | C_kMR3_line | near | 1.000 | 2 |
| MC_pairmean | SCMD | near | 1.000 | 5 |

## 6. Effect of the number of MRs m (k = 100; Figure 2)

Mean τ over seeds and over subjects with the same Ms (Ms = 3: 8 subjects; Ms = 6: grep, sqlite, duckdb). Per-subject curves: meta/fig2_tau_vs_m.csv / .pdf.

| Ms | metric | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| 3 | A_comp | 0.569 | 0.267 | 0.165 | — | — | — |
| 3 | A_kMR1_branch | 0.060 | -0.009 | 0.065 | — | — | — |
| 3 | A_kMR1_func | — | — | — | — | — | — |
| 3 | A_kMR1_line | 0.141 | 0.012 | 0.053 | — | — | — |
| 3 | A_kMR2_branch | 0.060 | 0.044 | 0.011 | — | — | — |
| 3 | A_kMR2_func | — | 0.051 | -0.004 | — | — | — |
| 3 | A_kMR2_line | 0.141 | 0.046 | 0.016 | — | — | — |
| 3 | A_kMR3_branch | 0.060 | 0.043 | 0.021 | — | — | — |
| 3 | A_kMR3_func | — | 0.051 | 0.013 | — | — | — |
| 3 | A_kMR3_line | 0.141 | 0.046 | 0.028 | — | — | — |
| 3 | BCMD | 0.427 | 0.001 | -0.022 | — | — | — |
| 3 | BFHD | 0.263 | 0.352 | 0.093 | — | — | — |
| 3 | BFMD | 0.275 | 0.315 | 0.047 | — | — | — |
| 3 | C_branch | 0.060 | -0.009 | 0.065 | — | — | — |
| 3 | C_common | 0.115 | 0.013 | 0.054 | — | — | — |
| 3 | C_diff | 0.624 | 0.296 | 0.130 | — | — | — |
| 3 | C_diff_entropy | 0.563 | 0.253 | 0.135 | — | — | — |
| 3 | C_func | — | — | — | — | — | — |
| 3 | C_gain | 0.295 | -0.002 | 0.054 | — | — | — |
| 3 | C_hit_diff | 0.368 | 0.558 | 0.226 | — | — | — |
| 3 | C_kMR1_branch | 0.060 | -0.009 | 0.065 | — | — | — |
| 3 | C_kMR1_func | — | — | — | — | — | — |
| 3 | C_kMR1_line | 0.141 | 0.012 | 0.053 | — | — | — |
| 3 | C_kMR2_branch | — | 0.052 | 0.009 | — | — | — |
| 3 | C_kMR2_func | — | 0.051 | -0.004 | — | — | — |
| 3 | C_kMR2_line | — | 0.051 | 0.010 | — | — | — |
| 3 | C_kMR3_branch | — | — | 0.082 | — | — | — |
| 3 | C_kMR3_func | — | — | 0.082 | — | — | — |
| 3 | C_kMR3_line | — | — | 0.082 | — | — | — |
| 3 | C_line | 0.141 | 0.012 | 0.053 | — | — | — |
| 3 | C_pair | 0.115 | 0.013 | 0.054 | — | — | — |
| 3 | C_random | -0.016 | 0.001 | 0.004 | — | — | — |
| 3 | C_size | — | — | — | — | — | — |
| 3 | C_sub | 0.572 | 0.279 | 0.073 | — | — | — |
| 3 | D_dist | 0.091 | 0.141 | 0.035 | — | — | — |
| 3 | D_exec | 0.070 | 0.093 | 0.026 | — | — | — |
| 3 | D_info | 0.000 | 0.129 | 0.122 | — | — | — |
| 3 | ED_cosine | 0.416 | 0.043 | -0.038 | — | — | — |
| 3 | ED_cosine_max | 0.421 | 0.054 | -0.003 | — | — | — |
| 3 | ED_edit | — | — | — | — | — | — |
| 3 | ED_edit_max | — | — | — | — | — | — |
| 3 | ED_jaccard | 0.417 | -0.002 | -0.039 | — | — | — |
| 3 | ED_jaccard_max | 0.473 | 0.086 | 0.013 | — | — | — |
| 3 | ED_weighted | 0.257 | 0.308 | -0.033 | — | — | — |
| 3 | ED_weighted_max | 0.454 | 0.095 | 0.008 | — | — | — |
| 3 | MC_branch | 0.657 | 0.320 | 0.155 | — | — | — |
| 3 | MC_func | 0.610 | 0.227 | 0.095 | — | — | — |
| 3 | MC_line | 0.624 | 0.296 | 0.130 | — | — | — |
| 3 | MC_pairmean | 0.417 | -0.002 | -0.036 | — | — | — |
| 3 | MC_perMR | 0.624 | 0.140 | 0.074 | — | — | — |
| 3 | MR_div | — | 0.202 | 0.078 | — | — | — |
| 3 | MTcov | — | — | 0.064 | — | — | — |
| 3 | MTcov_suite | 0.141 | 0.054 | 0.064 | — | — | — |
| 3 | SCMD | 0.417 | -0.002 | -0.036 | — | — | — |
| 3 | SFHD | 0.278 | 0.357 | 0.055 | — | — | — |
| 3 | SFMD | 0.275 | 0.316 | 0.046 | — | — | — |
| 3 | TD_levenshtein | -0.172 | -0.025 | -0.040 | — | — | — |
| 3 | TD_lexical | 0.008 | 0.036 | 0.087 | — | — | — |
| 3 | TD_tfidf | -0.020 | -0.181 | 0.038 | — | — | — |
| 3 | TSDm | -0.169 | 0.144 | 0.011 | — | — | — |
| 6 | A_comp | 0.181 | 0.181 | 0.189 | 0.271 | 0.271 | 0.259 |
| 6 | A_kMR1_branch | 0.080 | 0.012 | 0.034 | 0.080 | 0.101 | 0.042 |
| 6 | A_kMR1_func | 0.134 | 0.064 | 0.087 | 0.124 | 0.145 | 0.031 |
| 6 | A_kMR1_line | 0.102 | 0.034 | 0.044 | 0.082 | 0.098 | 0.046 |
| 6 | A_kMR2_branch | — | — | — | — | — | — |
| 6 | A_kMR2_func | — | — | — | — | — | — |
| 6 | A_kMR2_line | — | — | — | — | — | — |
| 6 | A_kMR3_branch | — | — | — | — | — | — |
| 6 | A_kMR3_func | — | — | — | — | — | — |
| 6 | A_kMR3_line | — | — | — | — | — | — |
| 6 | BCMD | -0.021 | 0.062 | 0.061 | 0.152 | 0.133 | 0.150 |
| 6 | BFHD | 0.534 | 0.465 | 0.396 | 0.323 | 0.240 | 0.095 |
| 6 | BFMD | 0.488 | 0.356 | 0.278 | 0.150 | 0.124 | 0.094 |
| 6 | C_branch | 0.262 | 0.155 | 0.109 | 0.150 | 0.159 | 0.145 |
| 6 | C_common | 0.144 | 0.063 | 0.063 | 0.101 | 0.103 | 0.047 |
| 6 | C_diff | 0.181 | 0.181 | 0.189 | 0.271 | 0.270 | 0.260 |
| 6 | C_diff_entropy | 0.183 | 0.183 | 0.191 | 0.272 | 0.271 | 0.260 |
| 6 | C_func | 0.233 | 0.163 | 0.126 | 0.166 | 0.191 | 0.139 |
| 6 | C_gain | 0.241 | 0.111 | 0.129 | 0.238 | 0.245 | 0.291 |
| 6 | C_hit_diff | 0.367 | 0.259 | 0.254 | 0.282 | 0.270 | 0.186 |
| 6 | C_kMR1_branch | 0.080 | 0.012 | 0.034 | 0.080 | 0.101 | 0.042 |
| 6 | C_kMR1_func | 0.134 | 0.064 | 0.087 | 0.124 | 0.145 | 0.031 |
| 6 | C_kMR1_line | 0.102 | 0.034 | 0.044 | 0.082 | 0.098 | 0.046 |
| 6 | C_kMR2_branch | — | — | — | — | — | — |
| 6 | C_kMR2_func | — | — | — | — | — | — |
| 6 | C_kMR2_line | — | — | — | — | — | — |
| 6 | C_kMR3_branch | — | — | — | — | — | — |
| 6 | C_kMR3_func | — | — | — | — | — | — |
| 6 | C_kMR3_line | — | — | — | — | — | — |
| 6 | C_line | 0.241 | 0.158 | 0.096 | 0.135 | 0.145 | 0.146 |
| 6 | C_pair | 0.144 | 0.063 | 0.063 | 0.101 | 0.103 | 0.047 |
| 6 | C_random | 0.012 | 0.024 | -0.005 | -0.009 | -0.011 | -0.010 |
| 6 | C_size | — | — | — | — | — | — |
| 6 | C_sub | 0.243 | 0.141 | 0.139 | 0.221 | 0.240 | 0.215 |
| 6 | D_dist | 0.124 | -0.027 | -0.009 | 0.029 | 0.062 | -0.006 |
| 6 | D_exec | 0.210 | 0.094 | 0.103 | 0.184 | 0.192 | 0.139 |
| 6 | D_info | 0.296 | 0.273 | 0.237 | 0.271 | 0.270 | 0.119 |
| 6 | ED_cosine | 0.244 | 0.199 | 0.142 | 0.163 | 0.174 | 0.122 |
| 6 | ED_cosine_max | 0.126 | 0.099 | 0.071 | 0.066 | 0.048 | 0.060 |
| 6 | ED_edit | — | — | — | — | — | — |
| 6 | ED_edit_max | — | — | — | — | — | — |
| 6 | ED_jaccard | 0.021 | 0.031 | 0.026 | 0.135 | 0.132 | 0.153 |
| 6 | ED_jaccard_max | -0.083 | 0.020 | 0.066 | 0.132 | 0.101 | 0.148 |
| 6 | ED_weighted | 0.282 | 0.303 | 0.242 | 0.255 | 0.224 | 0.129 |
| 6 | ED_weighted_max | 0.124 | 0.156 | 0.166 | 0.147 | 0.111 | 0.092 |
| 6 | MC_branch | 0.228 | 0.194 | 0.195 | 0.268 | 0.266 | 0.245 |
| 6 | MC_func | 0.171 | 0.192 | 0.187 | 0.249 | 0.268 | 0.246 |
| 6 | MC_line | 0.181 | 0.181 | 0.189 | 0.271 | 0.270 | 0.260 |
| 6 | MC_pairmean | 0.022 | 0.050 | 0.040 | 0.144 | 0.138 | 0.153 |
| 6 | MC_perMR | 0.181 | 0.201 | 0.186 | 0.236 | 0.251 | 0.264 |
| 6 | MR_div | — | -0.104 | -0.077 | -0.066 | -0.016 | 0.043 |
| 6 | MTcov | — | — | — | — | — | 0.238 |
| 6 | MTcov_suite | 0.241 | 0.234 | 0.216 | 0.270 | 0.264 | 0.238 |
| 6 | SCMD | 0.022 | 0.050 | 0.040 | 0.144 | 0.138 | 0.153 |
| 6 | SFHD | 0.529 | 0.465 | 0.385 | 0.314 | 0.234 | 0.096 |
| 6 | SFMD | 0.482 | 0.347 | 0.269 | 0.147 | 0.120 | 0.096 |
| 6 | TD_levenshtein | — | — | — | — | — | — |
| 6 | TD_lexical | — | — | — | — | — | — |
| 6 | TD_tfidf | — | — | — | — | — | — |
| 6 | TSDm | — | — | — | — | — | — |

## 7. Effect of suite size k (m = Ms)

| metric | 25 | 50 | 100 |
|---|---|---|---|
| A_comp | 0.197 | 0.200 | 0.203 |
| A_kMR1_branch | 0.138 | 0.102 | 0.056 |
| A_kMR1_func | 0.109 | 0.064 | 0.031 |
| A_kMR1_line | 0.108 | 0.104 | 0.049 |
| A_kMR2_branch | 0.109 | 0.057 | 0.011 |
| A_kMR2_func | 0.013 | 0.010 | -0.004 |
| A_kMR2_line | 0.072 | 0.067 | 0.016 |
| A_kMR3_branch | 0.107 | 0.054 | 0.021 |
| A_kMR3_func | 0.012 | 0.006 | 0.013 |
| A_kMR3_line | 0.070 | 0.063 | 0.028 |
| BCMD | 0.130 | 0.078 | 0.047 |
| BFHD | 0.163 | 0.097 | 0.094 |
| BFMD | 0.117 | 0.061 | 0.066 |
| C_branch | 0.175 | 0.145 | 0.097 |
| C_common | 0.096 | 0.098 | 0.050 |
| C_diff | 0.184 | 0.178 | 0.182 |
| C_diff_entropy | 0.185 | 0.186 | 0.185 |
| C_func | 0.154 | 0.162 | 0.139 |
| C_gain | 0.121 | 0.170 | 0.149 |
| C_hit_diff | 0.231 | 0.247 | 0.210 |
| C_kMR1_branch | 0.138 | 0.102 | 0.056 |
| C_kMR1_func | 0.109 | 0.064 | 0.031 |
| C_kMR1_line | 0.108 | 0.104 | 0.049 |
| C_kMR2_branch | 0.012 | 0.009 | 0.009 |
| C_kMR2_func | 0.009 | 0.010 | -0.004 |
| C_kMR2_line | 0.015 | 0.017 | 0.010 |
| C_kMR3_branch | -0.133 | -0.080 | 0.082 |
| C_kMR3_func | -0.133 | -0.080 | 0.082 |
| C_kMR3_line | -0.133 | -0.080 | 0.082 |
| C_line | 0.140 | 0.143 | 0.099 |
| C_pair | 0.096 | 0.098 | 0.050 |
| C_random | -0.015 | 0.027 | -0.002 |
| C_size | — | — | — |
| C_sub | 0.198 | 0.169 | 0.130 |
| D_dist | 0.085 | 0.065 | 0.019 |
| D_exec | 0.137 | 0.136 | 0.071 |
| D_info | 0.217 | 0.174 | 0.121 |
| ED_cosine | 0.102 | 0.064 | 0.026 |
| ED_cosine_max | 0.086 | 0.056 | 0.022 |
| ED_edit | — | — | — |
| ED_edit_max | — | — | — |
| ED_jaccard | 0.123 | 0.068 | 0.038 |
| ED_jaccard_max | 0.098 | 0.071 | 0.067 |
| ED_weighted | 0.131 | 0.072 | 0.032 |
| ED_weighted_max | 0.101 | 0.090 | 0.042 |
| MC_branch | 0.211 | 0.229 | 0.191 |
| MC_func | 0.139 | 0.159 | 0.156 |
| MC_line | 0.184 | 0.178 | 0.182 |
| MC_pairmean | 0.132 | 0.066 | 0.040 |
| MC_perMR | 0.160 | 0.155 | 0.150 |
| MR_div | 0.016 | 0.074 | 0.064 |
| MTcov | 0.214 | 0.167 | 0.134 |
| MTcov_suite | 0.214 | 0.167 | 0.134 |
| SCMD | 0.132 | 0.067 | 0.040 |
| SFHD | 0.145 | 0.076 | 0.071 |
| SFMD | 0.119 | 0.061 | 0.066 |
| TD_levenshtein | -0.061 | -0.116 | -0.040 |
| TD_lexical | -0.025 | -0.040 | 0.087 |
| TD_tfidf | -0.031 | 0.054 | 0.038 |
| TSDm | 0.044 | 0.072 | 0.011 |

## 8. Sensitivity to the ground truth (k = 100, m = Ms)

| metric | MS_mt | MS_mt_min | MS_mt_rel | MS_mt_rel_strict |
|---|---|---|---|---|
| A_comp | 0.212 | 0.113 | 0.212 | 0.203 |
| A_kMR1_branch | 0.055 | 0.094 | 0.055 | 0.056 |
| A_kMR1_func | 0.038 | 0.096 | 0.038 | 0.031 |
| A_kMR1_line | 0.050 | 0.100 | 0.050 | 0.049 |
| A_kMR2_branch | 0.011 | 0.004 | 0.011 | 0.011 |
| A_kMR2_func | -0.004 | -0.017 | -0.004 | -0.004 |
| A_kMR2_line | 0.016 | 0.008 | 0.016 | 0.016 |
| A_kMR3_branch | 0.021 | 0.014 | 0.021 | 0.021 |
| A_kMR3_func | 0.013 | -0.000 | 0.013 | 0.013 |
| A_kMR3_line | 0.028 | 0.020 | 0.028 | 0.028 |
| BCMD | 0.055 | 0.002 | 0.055 | 0.047 |
| BFHD | 0.100 | 0.062 | 0.100 | 0.094 |
| BFMD | 0.075 | 0.048 | 0.075 | 0.066 |
| C_branch | 0.108 | 0.112 | 0.108 | 0.097 |
| C_common | 0.051 | 0.094 | 0.051 | 0.050 |
| C_diff | 0.191 | 0.073 | 0.191 | 0.182 |
| C_diff_entropy | 0.194 | 0.097 | 0.194 | 0.185 |
| C_func | 0.156 | 0.099 | 0.156 | 0.139 |
| C_gain | 0.157 | 0.040 | 0.157 | 0.149 |
| C_hit_diff | 0.222 | 0.138 | 0.222 | 0.210 |
| C_kMR1_branch | 0.055 | 0.094 | 0.055 | 0.056 |
| C_kMR1_func | 0.038 | 0.096 | 0.038 | 0.031 |
| C_kMR1_line | 0.050 | 0.100 | 0.050 | 0.049 |
| C_kMR2_branch | 0.009 | -0.006 | 0.009 | 0.009 |
| C_kMR2_func | -0.004 | -0.017 | -0.004 | -0.004 |
| C_kMR2_line | 0.010 | -0.005 | 0.010 | 0.010 |
| C_kMR3_branch | 0.082 | 0.077 | 0.082 | 0.082 |
| C_kMR3_func | 0.082 | 0.077 | 0.082 | 0.082 |
| C_kMR3_line | 0.082 | 0.077 | 0.082 | 0.082 |
| C_line | 0.112 | 0.112 | 0.112 | 0.099 |
| C_pair | 0.051 | 0.094 | 0.051 | 0.050 |
| C_random | 0.001 | -0.001 | 0.001 | -0.002 |
| C_size | — | — | — | — |
| C_sub | 0.139 | 0.078 | 0.139 | 0.130 |
| D_dist | 0.017 | 0.002 | 0.017 | 0.019 |
| D_exec | 0.076 | 0.070 | 0.076 | 0.071 |
| D_info | 0.124 | 0.123 | 0.124 | 0.121 |
| ED_cosine | 0.042 | -0.012 | 0.042 | 0.026 |
| ED_cosine_max | 0.026 | 0.008 | 0.026 | 0.022 |
| ED_edit | — | — | — | — |
| ED_edit_max | — | — | — | — |
| ED_jaccard | 0.046 | -0.011 | 0.046 | 0.038 |
| ED_jaccard_max | 0.072 | 0.017 | 0.072 | 0.067 |
| ED_weighted | 0.045 | -0.004 | 0.045 | 0.032 |
| ED_weighted_max | 0.047 | 0.027 | 0.047 | 0.042 |
| MC_branch | 0.202 | 0.096 | 0.202 | 0.191 |
| MC_func | 0.164 | 0.046 | 0.164 | 0.156 |
| MC_line | 0.191 | 0.073 | 0.191 | 0.182 |
| MC_pairmean | 0.049 | -0.008 | 0.049 | 0.040 |
| MC_perMR | 0.171 | 0.061 | 0.171 | 0.150 |
| MR_div | 0.067 | 0.015 | 0.067 | 0.064 |
| MTcov | 0.151 | 0.110 | 0.151 | 0.134 |
| MTcov_suite | 0.151 | 0.110 | 0.151 | 0.134 |
| SCMD | 0.049 | -0.008 | 0.049 | 0.040 |
| SFHD | 0.078 | 0.034 | 0.078 | 0.071 |
| SFMD | 0.076 | 0.048 | 0.076 | 0.066 |
| TD_levenshtein | -0.040 | -0.070 | -0.040 | -0.040 |
| TD_lexical | 0.087 | 0.028 | 0.087 | 0.087 |
| TD_tfidf | 0.038 | -0.072 | 0.038 | 0.038 |
| TSDm | 0.011 | 0.002 | 0.011 | 0.011 |

## 9. Undefined cells

| subject | cells | undefined | gt_constant | metric_constant |
|---|---|---|---|---|
| duckdb | 3240 | 1080 | 0 | 1080 |
| replace | 1620 | 315 | 0 | 315 |
| sqlite | 3240 | 1080 | 0 | 1080 |
| tcas | 1620 | 480 | 0 | 480 |
| totinfo | 1620 | 324 | 0 | 324 |

Metrics undefined everywhere: `C_size`, `ED_edit`, `ED_edit_max`

## 10. Size control (m = Ms, k ∈ {25, 50, 100} pooled, seed 42) — mean over subjects

| metric | tau_raw | partial_tau_size | fixed_size_tau | incremental_r2 | logistic_gain |
|---|---|---|---|---|---|
| A_comp | 0.435 | 0.183 | 0.199 | 0.033 | — |
| A_kMR1_branch | 0.534 | 0.119 | 0.102 | 0.020 | — |
| A_kMR1_func | 0.369 | 0.077 | 0.105 | 0.007 | — |
| A_kMR1_line | 0.463 | 0.118 | 0.098 | 0.021 | — |
| A_kMR2_branch | 0.473 | 0.058 | 0.050 | 0.007 | — |
| A_kMR2_func | 0.369 | 0.009 | -0.014 | 0.001 | — |
| A_kMR2_line | 0.457 | 0.070 | 0.058 | 0.009 | — |
| A_kMR3_branch | 0.470 | 0.059 | 0.053 | 0.006 | — |
| A_kMR3_func | 0.368 | 0.013 | -0.008 | 0.001 | — |
| A_kMR3_line | 0.456 | 0.072 | 0.062 | 0.008 | — |
| BCMD | 0.075 | 0.078 | 0.107 | 0.009 | — |
| BFHD | 0.106 | 0.122 | 0.157 | 0.016 | — |
| BFMD | 0.126 | 0.077 | 0.104 | 0.009 | — |
| C_branch | 0.554 | 0.151 | 0.141 | 0.024 | — |
| C_common | 0.456 | 0.109 | 0.089 | 0.018 | — |
| C_diff | 0.461 | 0.172 | 0.182 | 0.029 | — |
| C_diff_entropy | 0.421 | 0.168 | 0.179 | 0.029 | — |
| C_func | 0.408 | 0.114 | 0.147 | 0.013 | — |
| C_gain | 0.380 | 0.126 | 0.132 | 0.020 | — |
| C_hit_diff | 0.517 | 0.234 | 0.256 | 0.042 | — |
| C_kMR1_branch | 0.534 | 0.119 | 0.102 | 0.020 | — |
| C_kMR1_func | 0.369 | 0.077 | 0.105 | 0.007 | — |
| C_kMR1_line | 0.463 | 0.118 | 0.098 | 0.021 | — |
| C_kMR2_branch | 0.366 | 0.010 | -0.010 | 0.001 | — |
| C_kMR2_func | 0.368 | 0.007 | -0.016 | 0.001 | — |
| C_kMR2_line | 0.369 | 0.018 | -0.001 | 0.001 | — |
| C_kMR3_branch | 0.072 | 0.034 | 0.064 | 0.001 | — |
| C_kMR3_func | 0.073 | 0.034 | 0.064 | 0.001 | — |
| C_kMR3_line | 0.073 | 0.034 | 0.064 | 0.001 | — |
| C_line | 0.482 | 0.146 | 0.131 | 0.025 | — |
| C_pair | 0.456 | 0.109 | 0.089 | 0.018 | — |
| C_random | -0.034 | -0.005 | -0.011 | 0.001 | — |
| C_size | 0.702 | 0.000 | 0.000 | 0.000 | — |
| C_sub | 0.527 | 0.178 | 0.179 | 0.027 | — |
| D_dist | -0.251 | 0.034 | 0.055 | 0.005 | — |
| D_exec | 0.306 | 0.102 | 0.102 | 0.016 | — |
| D_info | 0.205 | 0.153 | 0.182 | 0.027 | — |
| ED_cosine | 0.072 | 0.067 | 0.086 | 0.008 | — |
| ED_cosine_max | 0.286 | 0.063 | 0.062 | 0.006 | — |
| ED_edit | — | — | — | — | — |
| ED_edit_max | — | — | — | — | — |
| ED_jaccard | 0.066 | 0.068 | 0.093 | 0.009 | — |
| ED_jaccard_max | 0.291 | 0.080 | 0.085 | 0.008 | — |
| ED_weighted | 0.054 | 0.072 | 0.095 | 0.009 | — |
| ED_weighted_max | 0.295 | 0.076 | 0.077 | 0.009 | — |
| MC_branch | 0.496 | 0.189 | 0.206 | 0.034 | — |
| MC_func | 0.424 | 0.149 | 0.157 | 0.022 | — |
| MC_line | 0.461 | 0.172 | 0.182 | 0.029 | — |
| MC_pairmean | 0.072 | 0.073 | 0.100 | 0.008 | — |
| MC_perMR | 0.474 | 0.141 | 0.147 | 0.016 | — |
| MR_div | -0.382 | 0.001 | 0.019 | 0.007 | — |
| MTcov | 0.589 | 0.159 | 0.167 | 0.026 | — |
| MTcov_suite | 0.589 | 0.159 | 0.167 | 0.026 | — |
| SCMD | 0.072 | 0.074 | 0.100 | 0.008 | — |
| SFHD | 0.093 | 0.103 | 0.133 | 0.012 | — |
| SFMD | 0.130 | 0.077 | 0.102 | 0.009 | — |
| TD_levenshtein | 0.039 | -0.024 | -0.023 | 0.004 | — |
| TD_lexical | 0.158 | 0.034 | 0.054 | 0.000 | — |
| TD_tfidf | 0.100 | 0.019 | 0.031 | 0.000 | — |
| TSDm | 0.568 | 0.057 | 0.079 | 0.010 | — |

## 11. Binary outcome — per-fault correlations (Table IV configuration)

**point_biserial** (mean over usable faults):

| metric | replace | sqlite | tcas | totinfo |
|---|---|---|---|---|
| A_comp | 0.188 | 0.037 | 0.009 | -0.001 |
| A_kMR1_branch | 0.005 | -0.035 | -0.000 | 0.032 |
| A_kMR1_func | — | -0.040 | — | — |
| A_kMR1_line | 0.032 | -0.028 | — | 0.010 |
| A_kMR2_branch | -0.020 | — | -0.021 | 0.020 |
| A_kMR2_func | -0.016 | — | -0.013 | 0.008 |
| A_kMR2_line | -0.018 | — | -0.011 | 0.017 |
| A_kMR3_branch | -0.020 | — | -0.022 | 0.037 |
| A_kMR3_func | -0.016 | — | -0.014 | 0.033 |
| A_kMR3_line | -0.018 | — | -0.012 | 0.036 |
| BCMD | 0.021 | -0.021 | 0.020 | -0.047 |
| BFHD | 0.022 | -0.081 | 0.020 | 0.009 |
| BFMD | 0.018 | -0.140 | 0.020 | 0.034 |
| C_branch | 0.005 | 0.018 | -0.000 | 0.032 |
| C_common | 0.032 | -0.035 | — | 0.012 |
| C_diff | 0.188 | 0.037 | 0.008 | -0.001 |
| C_diff_entropy | 0.189 | 0.037 | 0.008 | -0.001 |
| C_func | — | 0.025 | — | — |
| C_gain | 0.191 | 0.044 | -0.018 | -0.019 |
| C_hit_diff | 0.137 | 0.001 | 0.008 | -0.028 |
| C_kMR1_branch | 0.005 | -0.035 | -0.000 | 0.032 |
| C_kMR1_func | — | -0.040 | — | — |
| C_kMR1_line | 0.032 | -0.028 | — | 0.010 |
| C_kMR2_branch | -0.020 | — | -0.021 | 0.017 |
| C_kMR2_func | -0.016 | — | -0.013 | 0.008 |
| C_kMR2_line | -0.018 | — | -0.011 | 0.016 |
| C_kMR3_branch | — | — | -0.007 | 0.032 |
| C_kMR3_func | — | — | -0.006 | 0.033 |
| C_kMR3_line | — | — | -0.006 | 0.033 |
| C_line | 0.032 | 0.027 | — | 0.010 |
| C_pair | 0.032 | -0.035 | — | 0.012 |
| C_random | 0.056 | 0.039 | -0.009 | -0.031 |
| C_sub | 0.189 | 0.010 | 0.008 | 0.000 |
| D_dist | 0.036 | 0.019 | 0.011 | 0.041 |
| D_exec | 0.005 | 0.008 | -0.003 | 0.060 |
| D_info | 0.022 | 0.033 | 0.011 | 0.033 |
| ED_cosine | 0.035 | -0.059 | 0.014 | -0.023 |
| ED_cosine_max | 0.011 | 0.045 | -0.000 | -0.010 |
| ED_jaccard | 0.013 | -0.026 | 0.014 | -0.048 |
| ED_jaccard_max | -0.033 | 0.048 | 0.001 | -0.007 |
| ED_weighted | 0.020 | -0.075 | 0.014 | -0.033 |
| ED_weighted_max | 0.014 | -0.030 | 0.001 | 0.003 |
| MC_branch | 0.187 | 0.023 | 0.032 | -0.004 |
| MC_func | 0.197 | 0.058 | 0.017 | -0.002 |
| MC_line | 0.188 | 0.037 | 0.008 | -0.001 |
| MC_pairmean | 0.022 | -0.024 | 0.014 | -0.049 |
| MC_perMR | 0.189 | 0.014 | 0.002 | -0.033 |
| MR_div | 0.051 | 0.065 | -0.010 | -0.032 |
| MTcov | -0.004 | 0.016 | 0.001 | 0.024 |
| MTcov_suite | -0.004 | 0.016 | 0.001 | 0.024 |
| SCMD | 0.022 | -0.024 | 0.014 | -0.049 |
| SFHD | 0.034 | -0.072 | 0.015 | -0.018 |
| SFMD | 0.015 | -0.145 | 0.017 | 0.034 |
| TD_levenshtein | -0.039 | — | — | 0.002 |
| TD_lexical | -0.039 | — | — | — |
| TD_tfidf | -0.039 | — | — | — |
| TSDm | 0.001 | — | — | 0.054 |

**rank_biserial** (mean over usable faults):

| metric | replace | sqlite | tcas | totinfo |
|---|---|---|---|---|
| A_comp | 0.224 | 0.197 | 0.079 | 0.084 |
| A_kMR1_branch | -0.031 | -0.115 | -0.001 | 0.084 |
| A_kMR1_func | — | -0.118 | — | — |
| A_kMR1_line | 0.032 | -0.113 | — | 0.020 |
| A_kMR2_branch | -0.073 | — | -0.007 | 0.096 |
| A_kMR2_func | -0.059 | — | 0.000 | 0.052 |
| A_kMR2_line | -0.062 | — | -0.003 | 0.074 |
| A_kMR3_branch | -0.072 | — | -0.006 | 0.125 |
| A_kMR3_func | -0.059 | — | 0.002 | 0.080 |
| A_kMR3_line | -0.062 | — | -0.002 | 0.103 |
| BCMD | 0.026 | -0.095 | 0.084 | -0.122 |
| BFHD | 0.007 | -0.395 | 0.084 | 0.015 |
| BFMD | 0.010 | -0.586 | 0.084 | 0.045 |
| C_branch | -0.031 | 0.093 | -0.001 | 0.084 |
| C_common | 0.032 | -0.150 | — | 0.021 |
| C_diff | 0.182 | 0.197 | 0.063 | 0.020 |
| C_diff_entropy | 0.240 | 0.197 | 0.078 | 0.046 |
| C_func | — | 0.110 | — | — |
| C_gain | 0.210 | 0.202 | 0.004 | -0.039 |
| C_hit_diff | 0.163 | 0.055 | 0.063 | -0.052 |
| C_kMR1_branch | -0.031 | -0.115 | -0.001 | 0.084 |
| C_kMR1_func | — | -0.118 | — | — |
| C_kMR1_line | 0.032 | -0.113 | — | 0.020 |
| C_kMR2_branch | -0.066 | — | -0.006 | 0.081 |
| C_kMR2_func | -0.059 | — | 0.000 | 0.052 |
| C_kMR2_line | -0.064 | — | -0.003 | 0.069 |
| C_kMR3_branch | — | — | -0.002 | 0.026 |
| C_kMR3_func | — | — | -0.002 | 0.025 |
| C_kMR3_line | — | — | -0.002 | 0.024 |
| C_line | 0.032 | 0.139 | — | 0.020 |
| C_pair | 0.032 | -0.150 | — | 0.021 |
| C_random | 0.100 | 0.197 | 0.014 | -0.101 |
| C_sub | 0.250 | 0.078 | 0.063 | 0.036 |
| D_dist | 0.052 | 0.027 | 0.029 | 0.140 |
| D_exec | 0.013 | 0.005 | 0.013 | 0.180 |
| D_info | -0.004 | 0.149 | 0.021 | 0.088 |
| ED_cosine | 0.025 | -0.229 | 0.080 | -0.061 |
| ED_cosine_max | -0.042 | 0.193 | 0.062 | 0.020 |
| ED_jaccard | 0.020 | -0.134 | 0.080 | -0.138 |
| ED_jaccard_max | -0.062 | 0.139 | 0.062 | 0.007 |
| ED_weighted | 0.021 | -0.329 | 0.080 | -0.053 |
| ED_weighted_max | -0.008 | -0.092 | 0.062 | 0.029 |
| MC_branch | 0.185 | 0.149 | 0.083 | 0.014 |
| MC_func | 0.203 | 0.259 | 0.063 | 0.000 |
| MC_line | 0.182 | 0.197 | 0.063 | 0.020 |
| MC_pairmean | 0.024 | -0.128 | 0.074 | -0.135 |
| MC_perMR | 0.224 | 0.048 | 0.062 | -0.093 |
| MR_div | 0.077 | 0.302 | -0.068 | -0.130 |
| MTcov | -0.047 | 0.050 | -0.030 | 0.087 |
| MTcov_suite | -0.047 | 0.050 | -0.030 | 0.087 |
| SCMD | 0.024 | -0.129 | 0.074 | -0.135 |
| SFHD | 0.031 | -0.336 | 0.075 | -0.070 |
| SFMD | 0.007 | -0.565 | 0.083 | 0.046 |
| TD_levenshtein | -0.029 | — | — | -0.016 |
| TD_lexical | -0.029 | — | — | — |
| TD_tfidf | -0.012 | — | — | — |
| TSDm | 0.026 | — | — | 0.180 |


Faults used (non-constant detection) / available:

| subject | n_used | n_faults |
|---|---|---|
| replace | 5 | 32 |
| sqlite | 1 | 83 |
| tcas | 35 | 41 |
| totinfo | 6 | 23 |

## 12. Failures and warnings

- score_duckdb: [score] duckdb done in 272.5 min; failed metrics: none
- score_grep: [score] grep done in 0.0 min; failed metrics: none
- score_print_tokens2: [score] print_tokens2 done in 0.0 min; failed metrics: none
- score_print_tokens: [score] print_tokens done in 0.0 min; failed metrics: none
- score_replace: [score] replace done in 20.7 min; failed metrics: none
- score_schedule2: [score] schedule2 done in 0.0 min; failed metrics: none
- score_schedule: [score] schedule done in 0.0 min; failed metrics: none
- score_sqlite: [score] sqlite done in 197.5 min; failed metrics: none
- score_tcas: [score] tcas done in 16.0 min; failed metrics: none
- score_totinfo: [score] totinfo done in 18.6 min; failed metrics: none
- score_z3: [score] z3 done in 0.0 min; failed metrics: none
- Note: a numpy-import Traceback in the score logs comes from an interrupted first launch (12:33, 7 Dec) whose process wrote into the same log files; it did not affect any chunk.

## 13. Files

- `meta/binary_outcome.csv` (30 KB)
- `meta/duplicate_map.csv` (0 KB)
- `meta/duplicates.csv` (1 KB)
- `meta/fig2_tau_vs_m.csv` (83 KB)
- `meta/fig2_tau_vs_m.pdf` (38 KB)
- `meta/fig2_tau_vs_m.png` (205 KB)
- `meta/k_sensitivity.csv` (20 KB)
- `meta/registered_meta.csv` (59 KB)
- `meta/report.md` (14 KB)
- `meta/size_control.csv` (26 KB)
- `meta/table4-rq1-full.tex` (4 KB)
- `meta/table4-rq1-k25-full.tex` (4 KB)
- `meta/table4-rq1-k25.tex` (1 KB)
- `meta/table4-rq1.tex` (1 KB)
- `meta/table4_pooled.csv` (11 KB)
- `meta/table4_rq1.csv` (81 KB)
- `meta/tau_all.csv` (3682 KB)
