# MTEval Test Adequacy Metrics & Formulations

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

To benchmark novel criteria against the full spectrum of prior art (Ba et al., ISSTA 2026; Chen et al.):

- **Follow-up Code Coverage Gain ($C_{\text{gain}}$ / $\text{followup\_gain}$)**:
  Measures the asymmetric code expansion unlocked specifically by the follow-up input:
  $$C_{\text{gain}}(T) = \frac{|\bigcup_{p = (t_{\text{src}}, t_{\text{fol}}) \in T} \left(Cov(t_{\text{fol}}) \setminus Cov(t_{\text{src}})\right)|}{N_{\text{entities}}}$$

- **Common Path Coverage ($C_{\text{common}}$ / $\text{cov\_common}$)**:
  Measures intersection code executed simultaneously by both source and follow-up inputs:
  $$C_{\text{common}}(T) = \frac{|\bigcup_{p = (t_{\text{src}}, t_{\text{fol}}) \in T} \left(Cov(t_{\text{src}}) \cap Cov(t_{\text{fol}})\right)|}{N_{\text{entities}}}$$

- **Hit-Count Weighted Metamorphic Coverage ($C_{\text{hit\_diff}}$ / $\text{mc\_hit}$)**:
  Measures the proportion of program entities where execution frequencies differ across arms:
  $$C_{\text{hit\_diff}}(T) = \frac{|\{e \mid \exists p=(t_{\text{src}}, t_{\text{fol}}) \in T, \text{hits}(t_{\text{src}}, e) \neq \text{hits}(t_{\text{fol}}, e)\}|}{N_{\text{entities}}}$$

- **Random Sampling Control Baseline ($C_{\text{random}}$ / $\text{random\_baseline}$)**:
  Empirical null-hypothesis baseline corresponding to uniform random test suite selection:
  $$C_{\text{random}}(T) = \frac{|T|}{N_{\text{pool}}}$$

- **Differential Entropy Coverage ($C_{\text{diff\_entropy}}$ [★ NOVEL METHOD])**:
  Weights metamorphic differential coverage by the Shannon entropy of execution frequencies, penalizing trivial branch toggling while rewarding deep loop/recursion exploration:
  $$C_{\text{diff\_entropy}}(T) = C_{\text{diff}}(T) \times \left(0.6 + 0.4 \times \frac{H(\text{Counts})}{\log_2(N_{\text{entities}})}\right)$$


---

### 5. State-of-the-Art Criteria from the Literature

All criteria below are computed from the same `elements` telemetry (per-pair source / follow-up coverage). Here $A = Cov(t_{\text{src}})$ and $B = Cov(t_{\text{fol}})$ for a pair $t$, and $N$ is the number of instrumented entities.

| Identifier | Source | Module |
|:---|:---|:---|
| `MC` | Ba, Jiang, Rigger. *Metamorphic Coverage*. ISSTA 2026 ([arXiv:2508.16307](https://arxiv.org/abs/2508.16307)) | `metamorphic_coverage.py` |
| `ED_manhattan`, `ED_jaccard` | Cao, Zhou, Chen. *On the Correlation between the Effectiveness of MRs and Dissimilarities of Test Case Executions*. QSIC 2013 | `metamorphic_coverage.py` |
| `C_kmr`, `C_mr` | Fu, Sun, Zhang, Liu. *Test Adequacy for Metamorphic Testing: Criteria, Measurement, and Implication* ([arXiv:2412.20692](https://arxiv.org/abs/2412.20692)) | `mr_coverage.py` |
| `DDU` (+ `DDU_density`, `DDU_diversity`, `DDU_uniqueness`) | Perez, Abreu, van Deursen. *A Test-suite Diagnosability Metric for Spectrum-based Fault Localization Approaches*. ICSE 2017 | `diagnosability.py` |
| `TSD_exec` | Feldt, Poulding, Clark, Yoo. *Test Set Diameter: Quantifying the Diversity of Sets of Test Cases*. ICST 2016 | `diameter.py` |

- **Metamorphic Coverage ($MC$)**: union of per-pair symmetric differences. Numerically equal to `C_diff`; registered under the paper's name.
  $$MC(T) = \frac{|\bigcup_{t \in T} (A \,\triangle\, B)|}{N}$$
- **Execution Manhattan Distance ($ED_{\text{manhattan}}$)**: mean per-pair coverage Manhattan distance. With branch coverage this is Cao et al.'s BCMD, which Ba et al. note equals $|MC(t)|$. It averages over pairs where MC takes the union.
  $$ED_{\text{manhattan}}(T) = \frac{1}{|T|}\sum_{t \in T} \frac{|A \,\triangle\, B|}{N}$$
- **Execution Jaccard Distance ($ED_{\text{jaccard}}$)**: mean per-pair Jaccard distance, independent of program size.
  $$ED_{\text{jaccard}}(T) = \frac{1}{|T|}\sum_{t \in T} \left(1 - \frac{|A \cap B|}{|A \cup B|}\right)$$
- **k-MR Coverage ($C_{\text{kmr}}$, default $k=2$)**: every entity $r$ is a test requirement; source input $s$ satisfies $r$ if its execution covers $r$; $SRO(s)$ is the set of distinct MRs used with $s$ in the suite.
  $$C^k_{MT}(T) = \frac{1}{N}\sum_{r} \max_{s \text{ covers } r} \min\left(\frac{|SRO(s)|}{k}, 1\right)$$
  Needs `telemetry["mr_ids"]` (filled by `Subject` from the `mr` field of `pairs.json`). Source inputs are identified by `telemetry["source_ids"]` (from a `source_id`/`source` field in `pairs.json`); without it every pair is its own source input, so the score is $\min(1/k, 1)$ times source-arm coverage. Use `KMRCoverage(k=...)` for other values of $k$.
- **MR Coverage ($C_{\text{mr}}$)**: fraction of the subject's MRs used by the suite, $|\{MR(t)\}_{t \in T}| / |S_{MR}|$.
- **DDU**: on the activity matrix (rows = pairs, entry = entity covered by either arm), $DDU = \rho' \cdot G \cdot U$ with $\rho' = 1 - |1 - 2\rho|$ (normalised density), $G = 1 - \sum_i n_i(n_i-1) / (|T|(|T|-1))$ (Gini-Simpson over identical rows) and $U = |\text{ambiguity groups}| / N$ (distinct columns).
- **Test Set Diameter ($TSD_{\text{exec}}$)**: multiset NCD (NCD1 form) over packed per-pair execution profiles, $C$ = zlib length.
  $$TSD(T) = \frac{C(T) - \min_{t} C(t)}{\max_{t} C(T \setminus \{t\})}$$
  Requires $|T|+1$ compressions; about 10 s for 200 pairs × 100k entities at the default zlib level 1.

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
