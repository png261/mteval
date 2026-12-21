# Real / seeded faults as a second ground truth (k = 100, m = Ms, 3 seeds)

## How informative are the faults?

n_informative = faults detected by some but not all suites; tau_cap = largest tau_b any metric could reach against FDR; tau_ms_vs_fdr = do MS and FDR order suites the same way?

| subject | n_suites | n_faults | n_detected_by_some | n_informative | fdr_constant | fdr_distinct | tau_cap | tau_ms_vs_fdr |
|---|---|---|---|---|---|---|---|---|
| tcas | 300 | 41 | 38 | 35 | False | 18.00 | 0.95 | 0.36 |
| totinfo | 300 | 23 | 11 | 6 | False | 6.00 | 0.86 | 0.25 |
| replace | 300 | 32 | 7 | 5 | False | 5.00 | 0.82 | 0.09 |
| schedule | 300 | 9 | 5 | 4 | False | 4.00 | 0.70 | 0.05 |
| schedule2 | 300 | 10 | 5 | 3 | False | 3.00 | 0.44 | 0.04 |
| print_tokens | 300 | 7 | 3 | 3 | False | 3.00 | 0.69 | 0.04 |
| print_tokens2 | 300 | 10 | 6 | 5 | False | 5.00 | 0.76 | 0.31 |
| grep | 300 | 1 | 0 | 0 | True | – | – | – |
| sqlite | 300 | 83 | 1 | 1 | False | 2.00 | 0.20 | 0.01 |


## tau_b against faults vs against mutants (same subjects, same suites)

| metric | n_subjects | tau_fault_median | tau_fault_pooled | tau_fault_ci_lo | tau_fault_ci_hi | tau_fault_i2 | tau_ms_median | tau_ms_pooled |
|---|---|---|---|---|---|---|---|---|
| MC_branch | 8 | 0.03 | 0.05 | -0.00 | 0.10 | 40.78 | 0.08 | 0.10 |
| C_line | 7 | 0.03 | 0.02 | -0.02 | 0.07 | 0.00 | 0.09 | 0.05 |
| A_kMR1_line | 7 | 0.03 | 0.02 | -0.03 | 0.06 | 0.00 | 0.02 | 0.04 |
| MC_func | 7 | 0.03 | 0.06 | -0.04 | 0.15 | 78.99 | 0.08 | 0.08 |
| C_hit_diff | 8 | 0.03 | 0.05 | 0.00 | 0.09 | 0.00 | 0.09 | 0.14 |
| C_func | 1 | 0.02 | – | – | – | – | 0.09 | – |
| C_common | 7 | 0.02 | 0.01 | -0.03 | 0.06 | 0.00 | 0.01 | 0.04 |
| MTcov_suite | 8 | 0.02 | 0.05 | -0.04 | 0.13 | 77.79 | 0.10 | 0.12 |
| TD_tfidf | 1 | 0.01 | – | – | – | – | 0.04 | – |
| C_random | 8 | 0.01 | 0.01 | -0.03 | 0.05 | 0.00 | 0.01 | 0.01 |
| BCMD | 8 | 0.01 | 0.00 | -0.04 | 0.04 | 7.56 | 0.05 | 0.04 |
| A_kMR2_line | 7 | 0.01 | -0.01 | -0.05 | 0.03 | 0.00 | 0.02 | 0.01 |
| MC_line | 8 | 0.00 | 0.03 | -0.03 | 0.09 | 54.33 | 0.08 | 0.10 |
| C_branch | 8 | 0.00 | -0.00 | -0.04 | 0.04 | 0.00 | 0.11 | 0.09 |
| SCMD | 8 | 0.00 | -0.00 | -0.04 | 0.04 | 11.89 | 0.03 | 0.03 |
| TSDm | 6 | 0.00 | -0.00 | -0.05 | 0.05 | 0.00 | 0.01 | 0.01 |
| C_kMR2_line | 7 | -0.01 | -0.02 | -0.06 | 0.03 | 0.00 | -0.00 | 0.01 |
| C_gain | 8 | -0.01 | 0.03 | -0.06 | 0.11 | 75.77 | 0.07 | 0.07 |
| TD_levenshtein | 6 | -0.01 | -0.02 | -0.06 | 0.03 | 0.00 | -0.01 | -0.02 |


Spearman between the ranking of metrics by faults and by mutants: 0.44 (19 metrics)


Delta-tau vs C_line against faults significant after Holm: 3 of 109 tests: C_gain@replace, MC_func@replace, MTcov_suite@print_tokens2


## MC_line per subject

| subject | tau_fault | tau_ms | delta_fault | ci_lo | ci_hi |
|---|---|---|---|---|---|
| tcas | 0.03 | 0.08 | – | – | – |
| totinfo | -0.02 | -0.10 | -0.02 | -0.15 | 0.11 |
| replace | 0.20 | 0.43 | 0.14 | -0.01 | 0.29 |
| schedule | -0.04 | 0.08 | -0.07 | -0.19 | 0.07 |
| schedule2 | -0.04 | 0.03 | -0.02 | -0.17 | 0.14 |
| print_tokens | -0.02 | 0.10 | -0.06 | -0.18 | 0.06 |
| print_tokens2 | 0.11 | 0.06 | 0.08 | -0.06 | 0.22 |
| sqlite | 0.04 | 0.12 | 0.01 | -0.05 | 0.07 |
