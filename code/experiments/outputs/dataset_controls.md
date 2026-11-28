# Dataset validity controls (Defect4MR evaluation)

Archive md5 f6774f228aa444c3d29fc2024ec81600; seed 0; 34 cases, 136 suites (case x MR group); 2000 permutations; library versions: numpy 2.5.5, scipy 1.18.1.

## 0. What the truth looks like

| Group | Relations | Units | Mean truth | Distinct truth values | Union truth (any relation detects) |
|---|---|---|---|---|---|
| T1 | 1 | 34 | 1.000 | 1 | 1.000 |
| B1 | 3 | 34 | 0.118 | 2 | 0.118 |
| B2 | 3 | 34 | 0.049 | 2 | 0.147 |
| A1 | 2 | 34 | 0.397 | 3 | 0.588 |

Overall: 4 distinct mean-truth values, 2 union-truth values; tau-b ceiling with ties: 0.772 (mean) and 0.708 (union). Units with constant truth cannot be ranked: the T1 group (truth = 1 in every case) is 34 of 136 units.

## 1. Negative control: shuffled truth

p-values are two-sided permutation p-values (no multiple-comparison correction; 8 metrics). 'within-group tau' is Kendall tau-b computed inside each group of equal suite size and averaged weighted by group size, so a metric that only re-expresses size scores about 0.

### Truth = fraction of relations that detect the defect (published)

| Metric | tau (all) | p, global shuffle | tau (no T1) | within-group tau | p, inside-group shuffle | null sd |
|---|---|---|---|---|---|---|
| MS_mt | 0.181 | 0.0070 | 0.153 | 0.084 | 0.3038 | 0.080 |
| MS_mt_crash | 0.181 | 0.0080 | 0.153 | 0.084 | 0.2974 | 0.079 |
| MS_mt_rel | 0.175 | 0.0105 | 0.092 | 0.022 | 0.8016 | 0.082 |
| MS_mt_min | 0.233 | 0.0025 | 0.120 | 0.085 | 0.3548 | 0.092 |
| MR_FDR | 0.252 | 0.0010 | 0.125 | 0.009 | 0.9030 | 0.079 |
| MR_FDR_mr | 0.252 | 0.0005 | 0.125 | 0.009 | 0.9095 | 0.080 |
| FDR_pair | 0.253 | 0.0005 | 0.126 | 0.009 | 0.9235 | 0.081 |
| MR_div | -0.311 | 0.0005 | 0.085 | 0.173 | 0.0415 | 0.083 |

### Truth = union (the suite detects the defect if any relation does)

| Metric | tau (all) | p, global shuffle | tau (no T1) | within-group tau | p, inside-group shuffle | null sd |
|---|---|---|---|---|---|---|
| MS_mt | 0.197 | 0.0045 | 0.159 | 0.097 | 0.2374 | 0.083 |
| MS_mt_crash | 0.197 | 0.0050 | 0.159 | 0.097 | 0.2499 | 0.083 |
| MS_mt_rel | 0.179 | 0.0125 | 0.096 | 0.029 | 0.7356 | 0.085 |
| MS_mt_min | 0.227 | 0.0055 | 0.123 | 0.082 | 0.3878 | 0.095 |
| MR_FDR | 0.251 | 0.0010 | 0.128 | 0.020 | 0.8171 | 0.083 |
| MR_FDR_mr | 0.251 | 0.0005 | 0.128 | 0.020 | 0.8071 | 0.083 |
| FDR_pair | 0.252 | 0.0005 | 0.129 | 0.020 | 0.7966 | 0.083 |
| MR_div | -0.246 | 0.0015 | 0.111 | 0.199 | 0.0135 | 0.084 |

## 2. Baselines

| Baseline | tau vs mean truth | tau vs union truth |
|---|---|---|
| suite size alone | -0.746 | -0.686 |
| random score (mean of 200 draws) | 0.002 | 0.001 |

A metric is only informative about the defect if it beats 'suite size alone' within groups (section 1), because size is free.

## 3. Positive control: truth plus noise

score = truth + N(0, sigma). The pipeline must recover a high tau at small sigma and lose it as sigma grows.

| sigma | tau (all) | within-group tau |
|---|---|---|
| 0.0 | 1.000 | 1.000 |
| 0.1 | 0.771 | 0.599 |
| 0.25 | 0.710 | 0.502 |
| 0.5 | 0.479 | 0.236 |
| 1.0 | 0.377 | 0.243 |
| 2.0 | 0.040 | -0.088 |

## 4. Power: planted signal inside size groups

score = d * truth + N(0, 1) added independently to every unit, then the inside-group shuffle test at alpha = 0.05 (150 simulated datasets, 300 permutations each). Units are treated as independent, so real power is lower than shown (suites of one case are correlated).

| planted d | mean within-group tau | power |
|---|---|---|
| 0.25 | 0.045 | 0.06 |
| 0.5 | 0.102 | 0.27 |
| 1.0 | 0.203 | 0.74 |
| 2.0 | 0.356 | 0.99 |

## 5. Reading

- Metrics with a within-group signal at p < 0.05 (uncorrected): mean truth: MR_div; union truth: MR_div.
- Compare the 'tau (all)' and 'within-group tau' columns: the drop is the part of the apparent predictive power that is only suite size or group membership.
- If the planted-signal power in section 4 is low for the effect sizes you care about, add cases before polishing anything else.
