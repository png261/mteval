# MTEval Test Adequacy Metrics & Formulations

> **Status.** This document describes the ten criteria of the first design. The registry now holds 64 measures; the full list, with the source paper and verification of each, is the generated [REGISTRY.md](REGISTRY.md). The measures the paper evaluates (MC, BCMD, k-MR, TSDm, TD and the coverage baselines) are defined in the paper, Section II-B.

[![Metrics](https://img.shields.io/badge/Adequacy_Criteria-10_Standardized-blue.svg)](METRICS.md)
[![Category](https://img.shields.io/badge/Category-Structural%20%7C%20Metamorphic%20%7C%20Diversity-orange.svg)](METRICS.md)

This document provides formal mathematical definitions, algorithmic properties, and implementation details for the 10 test adequacy criteria implemented in **MTEval**.

---

## 📌 Categorization of Adequacy Criteria

MTEval groups test adequacy metrics into three complementary dimensions:

1. **Structural Coverage**: Standard program execution coverage ($C_{\text{stmt}}, C_{\text{branch}}, C_{\text{func}}$).
2. **Metamorphic-Specific Coverage**: Differential and dual-execution path traversal ($C_{\text{diff}}, C_{\text{pair}}, C_{\text{sub}}$).
3. **Execution & Information Diversity**: Multi-test variety and entropy metrics ($D_{\text{exec}}, D_{\text{dist}}, D_{\text{info}}, A_{\text{comp}}$).

---

## 🏛️ Mathematical Formulations

### 1. Structural Coverage Criteria

- **Statement Coverage ($C_{\text{stmt}}$)**:
  $$C_{\text{stmt}}(T) = \frac{|\bigcup_{t \in T} Lines(t)|}{N_{\text{lines}}}$$

- **Branch Coverage ($C_{\text{branch}}$)**:
  $$C_{\text{branch}}(T) = \frac{|\bigcup_{t \in T} Branches(t)|}{N_{\text{branches}}}$$

- **Function Coverage ($C_{\text{func}}$)**:
  $$C_{\text{func}}(T) = \frac{|\bigcup_{t \in T} Functions(t)|}{N_{\text{functions}}}$$

---

### 2. Metamorphic-Specific Criteria (Mitigating Common Path Blindness)

Standard structural coverage suffers from **Common Path Blindness**: test pairs traversing identical paths can achieve high structural coverage while failing to expose metamorphic relation violations.

- **Differential Coverage ($C_{\text{diff}}$)**:
  Measures the proportion of program entities exhibiting *differential execution* between source input $t_{\text{src}}$ and follow-up input $t_{\text{fol}}$:
  $$C_{\text{diff}}(T) = \frac{|\bigcup_{p = (t_{\text{src}}, t_{\text{fol}}) \in T} \left(Cov(t_{\text{src}}) \oplus Cov(t_{\text{fol}})\right)|}{N_{\text{entities}}}$$
  where $\oplus$ is the symmetric difference (XOR). A block is differentially covered if visited by one arm but NOT the other.

- **Pairwise Coverage ($C_{\text{pair}}$)**:
  Measures joint co-execution across both metamorphic arms:
  $$C_{\text{pair}}(T) = \frac{|\bigcup_{p \in T} \left(Cov(t_{\text{src}}) \cap Cov(t_{\text{fol}})\right)|}{N_{\text{entities}}}$$

- **Subsumption Coverage ($C_{\text{sub}}$)**:
  Balances differential and co-execution coverage against the independent path basis:
  $$C_{\text{sub}}(T) = \frac{1}{2} \left(C_{\text{diff}}(T) + C_{\text{pair}}(T)\right)$$

---

### 3. Diversity & Information-Theoretic Criteria

- **Execution Profile Diversity ($D_{\text{exec}}$)**:
  Measures variance in frequency hit counts across tests, applying a $\log_2$ damping function to mitigate loop explosion:
  $$D_{\text{exec}}(T) = \frac{\text{mean}_j\left(\sigma\left(\log_2(Count_{i,j} + 1)\right)\right)}{\max_j\left(\sigma\left(\log_2(Count_{i,j} + 1)\right)\right) + \epsilon}$$

- **Geometric Distance Diversity ($D_{\text{dist}}$)**:
  Evaluates the dispersion of test cases in execution space using precomputed pairwise Jaccard distance matrices:
  $$D_{\text{dist}}(T) = \frac{1}{|T|(|T|-1)} \sum_{p_i, p_j \in T, i \ne j} D_{\text{cov}}(p_i, p_j)$$

- **Information-Theoretic Diversity ($D_{\text{info}}$)**:
  Evaluates the Shannon entropy of the test suite's execution distribution across basic blocks:
  $$P_j = \frac{\sum_{i \in T} Count_{i,j}}{\sum_{i, k} Count_{i,k}}, \quad H(T) = -\sum_{P_j > 0} P_j \log_2 P_j$$
  $$D_{\text{info}}(T) = \frac{H(T)}{\log_2(N_{\text{entities}})}$$

- **Harmonic Composite Adequacy ($A_{\text{comp}}$)**:
  Harmonic mean (F1-score analog) balancing structural differential coverage and information entropy:
  $$A_{\text{comp}}(T) = \frac{2 \cdot C_{\text{diff}}(T) \cdot D_{\text{info}}(T)}{C_{\text{diff}}(T) + D_{\text{info}}(T)}$$

---

### 4. Classical & Literature Baseline Criteria

Reference points and controls. Only `C_diff` (= MC of Ba et al., ISSTA 2026) and the hit-count variant `C_hit_diff` (an option of the authors' artifact, not described in the paper text) come from the literature. `C_gain`, `C_common`, `C_pair`, `C_sub`, `C_random` and `C_diff_entropy` are defined by this project. The registry reference ([REGISTRY.md](REGISTRY.md)) lists the source and how it was verified for every metric:

- **Follow-up Code Coverage Gain ($C_{\text{gain}}$ / $\text{followup\_gain}$)**:
  Measures the asymmetric code expansion unlocked specifically by the follow-up input:
  $$C_{\text{gain}}(T) = \frac{|\bigcup_{p = (t_{\text{src}}, t_{\text{fol}}) \in T} \left(Cov(t_{\text{fol}}) \setminus Cov(t_{\text{src}})\right)|}{N_{\text{entities}}}$$

- **Common Path Coverage ($C_{\text{common}}$ / $\text{cov\_common}$)**:
  Measures intersection code executed simultaneously by both source and follow-up inputs:
  $$C_{\text{common}}(T) = \frac{|\bigcup_{p = (t_{\text{src}}, t_{\text{fol}}) \in T} \left(Cov(t_{\text{src}}) \cap Cov(t_{\text{fol}})\right)|}{N_{\text{entities}}}$$

- **Hit-Count Differential Metamorphic Coverage ($C_{\text{hit\_diff}}$ / $\text{mc\_hit}$)**:
  Measures the proportion of program entities where execution frequencies differ across arms:
  $$C_{\text{hit\_diff}}(T) = \frac{|\{e \mid \exists p=(t_{\text{src}}, t_{\text{fol}}) \in T, \text{hits}(t_{\text{src}}, e) \neq \text{hits}(t_{\text{fol}}, e)\}|}{N_{\text{entities}}}$$

- **Random Sampling Control Baseline ($C_{\text{random}}$ / $\text{random\_baseline}$)**:
  Empirical null-hypothesis baseline corresponding to uniform random test suite selection:
  $$C_{\text{random}}(T) = \frac{|T|}{N_{\text{pool}}}$$

- **Differential Entropy Coverage ($C_{\text{diff\_entropy}}$ [★ NOVEL METHOD])**:
  Weights metamorphic differential coverage by the Shannon entropy of execution frequencies, penalizing trivial branch toggling while rewarding deep loop/recursion exploration:
  $$C_{\text{diff\_entropy}}(T) = C_{\text{diff}}(T) \times \left(0.6 + 0.4 \times \frac{H(\text{Counts})}{\log_2(N_{\text{entities}})}\right)$$


---

### 5. Mutation & Fault-Detection Criteria (MT-aware)

A mutant $m$ is **killed** by pair $t$ when running $t$ on $m$ violates the MR of $t$ (`kill_matrix`). Crashes and timeouts are kept separately (`crash_matrix`). `Subject` builds both matrices from `mutants_all.json` / `mutants.json` (fields `kills`, `crashes`, `timeouts`), plus `mutant_valid`, `minimal_mask` (from `mutant_subsumption.json`) and per-pair `mr_ids` (from `pairs.json`). $M$ denotes the valid mutants and $P_r$ the pairs of MR $r$.

| Identifier | Module | Definition |
|:---|:---|:---|
| `MS_mt` | `mutation.py` | $\lvert\{m \in M : \exists t \in T \text{ violating } MR(t) \text{ on } m\}\rvert / \lvert M\rvert$ |
| `MS_mt_crash` | `mutation.py` | as `MS_mt`, crashes / timeouts also count as kills |
| `MS_mt_rel` | `mutation.py` | denominator = mutants killed by the whole pool (excludes likely-equivalent mutants) |
| `MS_mt_min` | `mutation.py` | over the minimal (subsumption) mutant set, Ammann et al. ICST 2014 |
| `MR_div` | `mr_diversity.py` | mean MUT-model diversity over pairs of MRs used in $T$ (Xie et al., SQJ 2024) |
| `MR_FDR` | `fault_detection.py` | mean over MRs in $T$ of $\lvert\{m : \exists t \in P_r \cap T \text{ kills or crashes } m\}\rvert / \lvert M\rvert$ (crashes count as detection, Liu et al. TSE 2014) |
| `MR_FDR_mr` | `fault_detection.py` | as `MR_FDR`, MR violations only |
| `FDR_pair` | `fault_detection.py` | $\frac{1}{\lvert T\rvert \lvert M\rvert}\sum_{t \in T} \lvert\{m : t \text{ kills } m\}\rvert$ |

**MUT model / MR diversity.** For every MR $r$ the kill-rate table is $R[r,m] = \lvert\{t \in P_r : t \text{ kills } m\}\rvert / \lvert P_r\rvert$ and the killed set is $K_r = \{m : R[r,m] > 0\}$. Diversity between two MRs is the Jaccard distance $1 - \lvert K_i \cap K_j\rvert / \lvert K_i \cup K_j\rvert$. The exact formula of the (paywalled) MUT Model paper could not be verified; `mut_model()` exposes the table for alternative distances.

**Reports.** `mutant_kill_report()` (killed / crashed / survived per mutant), `mr_fault_detection_rates()` (per-MR `fdr` and `revealing_rate`) and `mr_diversity_scores()` (pairwise MR diversity).
**Generating kill data with Mull** (`mteval.mutation`):
1. Build the program with Mull's plugin: `clang -fpass-plugin=<mull-ir-frontend> -g -grecord-command-line prog.c -o prog`.
2. `discover_mutants(prog)` runs `mull-runner --dry-run --reporters SQLite` and returns the mutants; `read_mull_sqlite()` reads an existing report.
3. `MRMutantKiller(oracles={...}).run(mutants, pairs)` enables each mutant through its environment variable, runs both inputs of every pair and applies the MR oracle (`equal`, `equal_unordered_lines`, `numeric_close` or a callable). Pairs whose MR already fails on the original program are reported as `invalid_pairs`.
4. `write_mutation_outputs()` writes `mutants_all.json`, `mutant_subsumption.json` and `mutation_report.json` in the MTEval format.

> These criteria use mutant kills, i.e. the same ground truth meta-metrics compare against. Treat them as the fault-based reference (and as targets for MR selection), not as independent predictors of mutation score.

---

## 💻 Registering a Custom Metric

You can implement any new metric with the `@register_metric` decorator:

```python
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric

@register_metric("C_custom", category="custom")
class CustomAdequacy(BaseAdequacyMetric):
    def compute(self, suite_indices: np.ndarray, telemetry: dict) -> float:
        elements = telemetry.get("elements")
        selected = elements[suite_indices]
        return float(np.mean(selected > 0))
```
