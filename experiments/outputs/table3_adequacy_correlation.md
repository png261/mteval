# Table 3: Test Adequacy Criteria Correlation with Fault Detection & Mutation Score

| Adequacy Criterion | Category | Spearman $\rho$ | Kendall $\tau$ | CPB Resilient (Bypasses Blindness) |
|:---|:---:|:---:|:---:|:---:|
| **`C_stmt`** | Structural | +0.5740 | +0.4316 | No |
| **`C_branch`** | Structural | +0.5763 | +0.4526 | No |
| **`C_common`** | Baseline | +0.6478 | +0.4632 | No |
| **`C_diff`** | Metamorphic | +0.4655 | +0.3158 | Yes |
| **`C_gain`** | Baseline | +0.6463 | +0.4947 | Partial |
| **`C_hit_diff`** | Baseline | +0.4655 | +0.3158 | Yes |
| **`C_random`** | Control | +0.8958 | +0.7263 | No |
| **`A_comp`** | Composite | +0.4414 | +0.3053 | Yes |
| **`C_diff_entropy`** | Novel Method | +0.5547 | +0.3858 | Yes [★] |
