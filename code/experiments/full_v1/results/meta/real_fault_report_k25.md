# Real / seeded faults as a second ground truth (k = 25, m = Ms, 3 seeds)

## How informative are the faults?

n_informative = faults detected by some but not all suites; tau_cap = largest tau_b any metric could reach against FDR; tau_ms_vs_fdr = do MS and FDR order suites the same way?

| subject | n_suites | n_faults | n_detected_by_some | n_informative | fdr_constant | fdr_distinct | tau_cap | tau_ms_vs_fdr |
|---|---|---|---|---|---|---|---|---|
| tcas | 300 | 41 | 38 | 38 | False | 18.00 | 0.96 | 0.27 |
| totinfo | 300 | 23 | 11 | 9 | False | 10.00 | 0.92 | 0.41 |
| replace | 300 | 32 | 7 | 5 | False | 4.00 | 0.80 | 0.23 |
| schedule | 300 | 9 | 5 | 5 | False | 5.00 | 0.77 | 0.05 |
| schedule2 | 300 | 10 | 5 | 5 | False | 4.00 | 0.57 | 0.49 |
| print_tokens | 300 | 7 | 3 | 3 | False | 4.00 | 0.80 | 0.44 |
| print_tokens2 | 300 | 10 | 6 | 6 | False | 7.00 | 0.90 | 0.63 |
| grep | 300 | 1 | 0 | 0 | True | – | – | – |
| sqlite | 300 | 83 | 1 | 1 | False | 2.00 | 0.14 | 0.01 |


## tau_b against faults vs against mutants (same subjects, same suites)

| metric | n_subjects | tau_fault_median | tau_fault_pooled | tau_fault_ci_lo | tau_fault_ci_hi | tau_fault_i2 | tau_ms_median | tau_ms_pooled |
|---|---|---|---|---|---|---|---|---|
| C_branch | 8 | 0.05 | 0.09 | -0.01 | 0.19 | 84.18 | 0.14 | 0.15 |
| C_common | 8 | 0.03 | 0.06 | 0.00 | 0.12 | 54.32 | 0.08 | 0.10 |
| A_kMR1_line | 8 | 0.03 | 0.08 | -0.02 | 0.17 | 81.31 | 0.09 | 0.11 |
| C_kMR2_line | 7 | 0.03 | 0.01 | -0.03 | 0.06 | 0.00 | 0.02 | 0.03 |
| MTcov_suite | 8 | 0.03 | 0.09 | -0.02 | 0.19 | 85.02 | 0.24 | 0.18 |
| SCMD | 8 | 0.03 | 0.02 | -0.03 | 0.07 | 32.35 | 0.04 | 0.07 |
| A_kMR2_line | 7 | 0.02 | 0.06 | -0.03 | 0.15 | 78.70 | 0.12 | 0.10 |
| MC_func | 8 | 0.02 | 0.02 | -0.03 | 0.08 | 43.33 | 0.05 | 0.07 |
| MC_branch | 8 | 0.02 | 0.02 | -0.02 | 0.07 | 26.89 | 0.09 | 0.12 |
| BCMD | 8 | 0.02 | 0.01 | -0.03 | 0.06 | 21.47 | 0.02 | 0.06 |
| C_hit_diff | 8 | 0.02 | 0.05 | -0.00 | 0.10 | 34.23 | 0.13 | 0.16 |
| MC_line | 8 | 0.02 | 0.03 | -0.01 | 0.07 | 11.43 | 0.06 | 0.10 |
| TSDm | 6 | 0.01 | 0.03 | -0.01 | 0.08 | 0.00 | -0.01 | 0.02 |
| C_line | 8 | 0.01 | 0.06 | -0.03 | 0.16 | 82.68 | 0.12 | 0.12 |
| C_random | 8 | 0.01 | 0.01 | -0.03 | 0.05 | 1.58 | -0.01 | -0.00 |
| TD_levenshtein | 6 | -0.00 | -0.00 | -0.05 | 0.04 | 0.00 | -0.04 | -0.05 |
| C_gain | 8 | -0.01 | 0.02 | -0.04 | 0.07 | 45.78 | 0.05 | 0.05 |
| TD_tfidf | 1 | -0.02 | – | – | – | – | -0.03 | – |
| C_func | 3 | -0.03 | 0.00 | -0.07 | 0.07 | 15.10 | 0.08 | 0.08 |


Spearman between the ranking of metrics by faults and by mutants: 0.45 (19 metrics)


Delta-tau vs C_line against faults significant after Holm: 2 of 126 tests: C_branch@totinfo, C_branch@replace


## MC_line per subject

| subject | tau_fault | tau_ms | delta_fault | ci_lo | ci_hi |
|---|---|---|---|---|---|
| tcas | 0.10 | 0.36 | 0.13 | -0.01 | 0.27 |
| totinfo | -0.04 | -0.04 | -0.17 | -0.28 | -0.06 |
| replace | 0.13 | 0.08 | 0.16 | 0.03 | 0.28 |
| schedule | -0.00 | 0.10 | -0.02 | -0.16 | 0.11 |
| schedule2 | -0.01 | -0.00 | -0.00 | -0.15 | 0.14 |
| print_tokens | 0.05 | 0.05 | -0.02 | -0.13 | 0.09 |
| print_tokens2 | 0.03 | 0.02 | -0.33 | -0.45 | -0.23 |
| sqlite | -0.03 | 0.23 | 0.01 | -0.06 | 0.05 |
