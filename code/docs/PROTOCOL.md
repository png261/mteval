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
