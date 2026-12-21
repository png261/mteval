# Defect4MR evaluation of MTEval's kill-matrix metrics

Archive: defect4mr_scientific.tar.gz (md5 f6774f228aa444c3d29fc2024ec81600). Cases: 34 with both a mutation matrix and a real-defect face; suites: 136 (case x MR group). Mutants per case: 38 (median).

Truth = fraction of the suite's relations that reproduce the *real* defect on the buggy arm (`reproduced_by_mr` in each case's realbugs.json). Score = the metric computed from the mutant kill matrix. The package does not record crash/timeout kills, so MS_mt_crash equals MS_mt and MR_FDR_mr equals MR_FDR. 

## Mean score and real-defect detection per MR group

| Group | MRs per suite | MS_mt | MS_mt_crash | MR_FDR | Real-defect detection |
|---|---|---|---|---|---|
| T1 | 1.0 | 0.363 | 0.363 | 0.363 | 1.000 |
| B1 | 3.0 | 0.263 | 0.263 | 0.187 | 0.118 |
| B2 | 3.0 | 0.218 | 0.218 | 0.155 | 0.049 |
| A1 | 2.0 | 0.339 | 0.339 | 0.280 | 0.397 |

## Does the metric predict real-defect detection?

Kendall tau-b over all 136 suites (95% CI: bootstrap over cases). 'tau | size' is the Kendall partial correlation controlling for the number of relations in the suite (T1 has 1, B1/B2 3, A1 2). Ceiling: ties in the truth cap tau-b at 0.772.

| Metric | NaN suites | tau | 95% CI | tau given size | Spearman | rank-biserial |
|---|---|---|---|---|---|---|
| MS_mt | 0 | 0.181 | [0.042, 0.322] | 0.062 | 0.233 | 0.277 |
| MS_mt_crash | 0 | 0.181 | [0.042, 0.322] | 0.062 | 0.233 | 0.277 |
| MS_mt_rel | 0 | 0.175 | [0.010, 0.334] | -0.002 | 0.216 | 0.239 |
| MS_mt_min | 0 | 0.233 | [0.073, 0.400] | 0.084 | 0.263 | 0.265 |
| MR_FDR | 0 | 0.252 | [0.100, 0.411] | 0.015 | 0.323 | 0.354 |
| MR_FDR_mr | 0 | 0.252 | [0.100, 0.411] | 0.015 | 0.323 | 0.354 |
| FDR_pair | 0 | 0.253 | [0.102, 0.411] | 0.015 | 0.324 | 0.355 |
| MR_div | 0 | -0.311 | [-0.408, -0.216] | 0.017 | -0.380 | -0.308 |

## Reading this

- Defect4MR's own conclusion (its README, 'two constructs') is that mutant kill rate and real-defect detection are different things; this table measures how far apart they are for MTEval's metrics.
- Units from the same case are not independent, hence the case-level bootstrap; with 34 cases the intervals are wide.
- T1 detects the real defect in every case (a ceiling), so most of the signal is between groups, which is what the size control checks.
