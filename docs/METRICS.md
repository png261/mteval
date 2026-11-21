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
