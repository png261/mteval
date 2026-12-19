# MTEval Evaluation Protocol (v1.2)

This document specifies the scientific and statistical protocol governing all evaluations produced by the `mteval` framework.

## 1. Test Suite Generation & Sampling
- **Suite Sizes**: $k \in \{25, 50, 100\}$ test cases per suite.
- **MR Distribution**: Sampled via symmetric Dirichlet distribution $\text{Dir}(\alpha)$ with $\alpha = 1.0$ (uniform simplex) to simulate realistic heterogeneous test distributions across Metamorphic Relations.
- **Seeds**: Deterministic PRNG seeds $S \in \{42, 1337, 2026\}$ to ensure exact multi-machine reproducibility.

## 2. Statistical Inferences
- **Correlation Coefficients**: 
  - Spearman rank correlation $\rho$ (monotonic relationship).
  - Kendall rank correlation $\tau_b$ (concordant pairs with tie corrections).
  - Fisher $z$-transformation: $z = \frac{1}{2}\ln\left(\frac{1 + r}{1 - r}\right)$ with variance $v = \frac{1}{N - 3}$.
- **Cross-Subject Synthesis**: DerSimonian-Laird Random-Effects model accounting for between-subject heterogeneity variance $\tau^2$.
- **Heterogeneity Quantification**: Cochran's $Q$ statistic and Higgins' $I^2 = \max\left(0, \frac{Q - df}{Q}\right) \times 100\%$.
- **Multi-Hypothesis Correction**: Holm-Bonferroni step-down procedure controlling Family-Wise Error Rate (FWER) at $\alpha = 0.05$.

## 3. Ground Truth Benchmarks
- **Mutants**: 44,403 Mull mutants across the 11 benchmark subjects (the whole first-order population of each subject; SQLite and DuckDB less 33 and 35 excluded mutants); 2,295 are killed by at least one valid pair, not counting crash or timeout cells and, for Z3, SAE pairs. See [LARGE_BENCHMARK.md](LARGE_BENCHMARK.md) and [release_v1/DATASHEET.md](release_v1/DATASHEET.md).
- **Real Defects**: 49 historical defects extracted from verified Git commits across 6 scientific domains (BLAS, FFT, Solvers, ODE, AI for Science, Sparse Core) classified under 5 Noether Meta-patterns ($m_{mono}, m_{conv}, m_{inv}, m_{adj}, m_{rev}$).

## 4. Main analysis of the paper (v3, recorded 2026-12-18)
Fixed on 2026-12-18, **after** preliminary per-system results were available (not pre-registered); every choice follows the original paper or is unfavourable to the new measures. Script: `code/experiments/full_v1/paper_v3.py` → `results/meta_v3/`.
- **Data**: `full_v1`, equal split ⌊k/m⌋, k = 100, m = M_s, 3 seeds pooled (300 suites per system); ground truth `MS_mt_rel_strict`.
- **Unit of analysis**: the system. Δτ = τ_b(X, MS) − τ_b(C_branch, MS) per system; mean over systems with a t-based 95% CI (n − 1 df) and t-test p.
- **Baseline**: `C_branch` (C_line reported alongside).
- **Tested measures** (one per original paper): `MC_line` (Ba), `BCMD` (Cao), `A_kMR3_branch` (Fu, k = 3 recommended for branch coverage), TD = `TD_lexical` + `TD_tfidf` (Giramata, 2 of 6 components), `TSDm` (Feldt). Holm over the measures defined on ≥ 3 systems.
- **RQ1 verdicts**: better/worse = significant after Holm; equivalent = whole CI within ±0.05; not better = upper CI bound < 0.10; otherwise inconclusive.
- **RQ2**: a protocol choice inflates results if it changes τ_b or Δτ by > 0.1; a CI that flips across 0 is reported separately.
- **RQ3 (post hoc)**: OLS of Δτ(MC_line) on the share of identical-arm pairs; predictive if the 95% CI of the slope excludes 0.
- **Robustness only (no Holm)**: MC_branch/func, mc_hit, SCMD/SFHD/BFHD, k-MR k = 1/2, TD_levenshtein, MTcoverage, MS_crash, MS_min, k = 25.
- **Data check**: τ_b of 7 systems (SIR) reproduced to 4 decimals from the Zenodo v1 packages on 2026-12-18; grep, SQLite, DuckDB, Z3 not rerun.
- **RQ2 revised 2026-12-19**: every protocol factor (pooling MR combinations at m = 1, Dirichlet vs uniform MR allocation, number of MRs, k = 25 vs 100) is measured as the per-system change of τ_b of each measure (baseline-free), mean over systems with a t CI (same inference as RQ1). Considerable change: |mean| > 0.1; a smaller change whose CI excludes 0 is reported separately. Output: `results/meta_v3/rq2_factors.csv`, paper table `table-rq2-factors.tex`.
