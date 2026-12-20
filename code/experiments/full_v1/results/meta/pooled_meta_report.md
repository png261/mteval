## Registered meta-metrics (median over subjects, k = 100, all MRs)

Left out as degenerate in this file: fault_revelation_lift, point_biserial, rank_biserial (outcome = MS > 0 is true for every suite; see the per-fault table below).

| metric | kendall_tau | spearman_rho | pearson_r | distance_corr | mutual_info | concordance_ratio | a12_median_split | auc_roc | top10_precision | selection_regret | false_security_rate | saturation_rate | false_alarm_rate | coeff_of_variation |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MC_branch | 0.12 | 0.16 | 0.16 | 0.16 | 0.18 | 0.56 | 0.55 | 0.54 | 0.23 | 0.13 | – | – | 0.01 | 0.07 |
| C_hit_diff | 0.10 | 0.14 | 0.15 | 0.16 | 0.20 | 0.56 | 0.55 | 0.57 | 0.21 | 0.08 | 0.00 | – | 0.00 | 0.03 |
| C_branch | 0.10 | 0.12 | 0.11 | 0.13 | 0.15 | 0.56 | 0.57 | 0.53 | 0.17 | 0.10 | 0.00 | – | 0.00 | 0.02 |
| C_line | 0.09 | 0.12 | 0.12 | 0.14 | 0.13 | 0.55 | 0.53 | 0.54 | 0.16 | 0.12 | 0.00 | 1.00 | 0.01 | 0.01 |
| TD_lexical | 0.09 | 0.11 | 0.14 | 0.17 | 0.03 | 0.60 | 0.50 | 0.53 | 0.22 | 0.13 | – | – | – | 0.00 |
| A_kMR1_branch | 0.09 | 0.11 | 0.10 | 0.13 | 0.15 | 0.55 | 0.56 | 0.53 | 0.14 | 0.13 | 0.00 | – | 0.00 | 0.02 |
| MC_line | 0.08 | 0.12 | 0.14 | 0.16 | 0.17 | 0.55 | 0.55 | 0.55 | 0.27 | 0.09 | – | – | 0.00 | 0.07 |
| MC_func | 0.07 | 0.09 | 0.09 | 0.11 | 0.09 | 0.54 | 0.55 | 0.53 | 0.20 | 0.10 | – | – | 0.00 | 0.12 |
| BCMD | 0.06 | 0.08 | 0.12 | 0.14 | 0.19 | 0.53 | 0.53 | 0.55 | 0.20 | 0.12 | 0.00 | 1.00 | 0.00 | 0.06 |
| SCMD | 0.05 | 0.07 | 0.10 | 0.14 | 0.17 | 0.52 | 0.50 | 0.54 | 0.20 | 0.12 | 0.00 | 1.00 | 0.00 | 0.09 |
| SFHD | 0.05 | 0.07 | 0.07 | 0.11 | 0.18 | 0.52 | 0.52 | 0.54 | 0.17 | 0.11 | 0.00 | 1.00 | 0.01 | 0.03 |
| BFHD | 0.04 | 0.06 | 0.08 | 0.12 | 0.19 | 0.52 | 0.53 | 0.55 | 0.16 | 0.11 | 0.00 | 1.00 | 0.01 | 0.04 |
| TD_tfidf | 0.04 | 0.06 | 0.14 | 0.17 | 0.03 | 0.52 | 0.51 | 0.51 | 0.22 | 0.13 | – | – | 0.01 | 2.90 |
| A_kMR3_branch | 0.03 | 0.04 | 0.02 | 0.10 | 0.14 | 0.51 | 0.50 | 0.51 | 0.17 | 0.11 | 0.00 | – | 0.01 | 0.21 |
| TSDm | 0.01 | 0.02 | 0.03 | 0.09 | 0.17 | 0.51 | 0.53 | 0.51 | 0.13 | 0.10 | 0.00 | – | 0.00 | 0.00 |
| TD_levenshtein | -0.01 | -0.01 | -0.02 | 0.14 | 0.15 | 0.50 | 0.48 | 0.50 | 0.13 | 0.12 | 0.00 | – | 0.01 | 0.00 |
| C_random | -0.02 | -0.03 | -0.03 | 0.08 | 0.18 | 0.49 | 0.49 | 0.49 | 0.10 | 0.14 | 0.00 | 1.00 | 0.01 | 0.58 |


## Does the ranking of metrics depend on the meta-metric?

Spearman between the ranking of Table IV metrics by each meta-metric and by Kendall τb (lower-is-better meta-metrics flipped). Near 1 = same ranking.

| meta_metric | n_metrics | spearman_with_kendall_ranking | top_metric |
|---|---|---|---|
| spearman_rho | 17 | 0.99 | MC_branch |
| pearson_r | 17 | 0.79 | MC_branch |
| distance_corr | 17 | 0.56 | TD_tfidf |
| mutual_info | 17 | 0.05 | C_hit_diff |
| concordance_ratio | 17 | 0.97 | TD_lexical |
| a12_median_split | 17 | 0.69 | C_branch |
| auc_roc | 17 | 0.60 | C_hit_diff |
| top10_precision | 17 | 0.59 | MC_line |
| selection_regret | 17 | 0.09 | C_hit_diff |
| false_security_rate | 12 | – | C_hit_diff |
| saturation_rate | 6 | – | C_line |
| false_alarm_rate | 16 | 0.37 | C_branch |


## Per-fault binary outcome (seeded / real faults)

Per subject: mean over faults of the correlation between metric score and 'suite detects this fault'; here the median over subjects.

| metric | method | median_over_subjects | n_subjects |
|---|---|---|---|
| C_line | point_biserial | 0.02 | 7 |
| MC_branch | point_biserial | 0.02 | 8 |
| BFHD | point_biserial | 0.02 | 8 |
| MC_func | point_biserial | 0.01 | 7 |
| SCMD | point_biserial | 0.01 | 8 |
| C_branch | point_biserial | 0.01 | 8 |
| C_random | point_biserial | 0.01 | 8 |
| SFHD | point_biserial | 0.01 | 8 |
| C_hit_diff | point_biserial | 0.01 | 8 |
| BCMD | point_biserial | 0.01 | 8 |
| MC_line | point_biserial | 0.01 | 8 |
| A_kMR1_branch | point_biserial | 0.00 | 8 |
| TSDm | point_biserial | -0.01 | 6 |
| TD_levenshtein | point_biserial | -0.01 | 6 |
| A_kMR3_branch | point_biserial | -0.02 | 7 |
| TD_tfidf | point_biserial | -0.04 | 1 |
| TD_lexical | point_biserial | -0.04 | 1 |
| MC_branch | rank_biserial | 0.06 | 8 |
| C_random | rank_biserial | 0.06 | 8 |
| MC_line | rank_biserial | 0.04 | 8 |
| C_hit_diff | rank_biserial | 0.03 | 8 |
| BFHD | rank_biserial | 0.02 | 8 |
| C_line | rank_biserial | 0.02 | 7 |
| TSDm | rank_biserial | 0.01 | 6 |
| C_branch | rank_biserial | 0.01 | 8 |
| MC_func | rank_biserial | 0.01 | 7 |
| SFHD | rank_biserial | 0.01 | 8 |
| A_kMR1_branch | rank_biserial | -0.00 | 8 |
| TD_tfidf | rank_biserial | -0.01 | 1 |
| TD_levenshtein | rank_biserial | -0.02 | 6 |
| TD_lexical | rank_biserial | -0.03 | 1 |
| SCMD | rank_biserial | -0.04 | 8 |
| BCMD | rank_biserial | -0.05 | 8 |
| A_kMR3_branch | rank_biserial | -0.10 | 7 |


## Size control (k = 25/50/100 pooled, median over subjects)

tau_raw mixes suite size; partial_tau_size and fixed_size_tau remove it.

| metric | tau_raw | partial_tau_size | fixed_size_tau | incremental_r2 |
|---|---|---|---|---|
| TSDm | 0.54 | 0.01 | 0.01 | 0.00 |
| A_kMR1_branch | 0.52 | 0.11 | 0.09 | 0.01 |
| C_branch | 0.52 | 0.11 | 0.09 | 0.01 |
| MC_branch | 0.50 | 0.12 | 0.14 | 0.01 |
| C_line | 0.50 | 0.12 | 0.13 | 0.01 |
| C_hit_diff | 0.46 | 0.20 | 0.20 | 0.02 |
| A_kMR3_branch | 0.44 | 0.08 | 0.07 | 0.00 |
| MC_line | 0.42 | 0.13 | 0.14 | 0.01 |
| MC_func | 0.36 | 0.08 | 0.05 | 0.00 |
| TD_lexical | 0.16 | 0.03 | 0.05 | 0.00 |
| TD_tfidf | 0.10 | 0.02 | 0.03 | 0.00 |
| BFHD | 0.07 | 0.09 | 0.10 | 0.01 |
| SFHD | 0.06 | 0.07 | 0.08 | 0.01 |
| SCMD | 0.06 | 0.02 | 0.02 | 0.01 |
| BCMD | 0.05 | 0.02 | 0.03 | 0.01 |
| C_random | -0.01 | -0.01 | 0.00 | 0.00 |
| TD_levenshtein | -0.01 | -0.03 | -0.03 | 0.00 |
