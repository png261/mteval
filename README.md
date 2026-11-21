# MTEval: A Multi-Scale Benchmark and Evaluation Framework for Metamorphic Testing

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)](https://www.python.org/)
[![DOI](https://img.shields.io/badge/Zenodo_DOI-10.5281%2Fzenodo.24424157-blue.svg)](https://zenodo.org/deposit/24424157)

**MTEval** is an open-source, reproducible evaluation framework and multi-scale benchmark designed to rigorously assess **Test Adequacy Criteria** for **Metamorphic Testing (MT)** across non-testable scientific computing domains, deep learning for science (PINNs), and exascale solvers.

---

## Key Highlights

- **Decoupled Architecture:** The Git repository contains only lightweight, fast execution code. All benchmark datasets (49 subjects, 1,124 mutants, 49 real defects, and execution telemetry) are hosted on Zenodo and cached automatically.
- **7 Test Adequacy Criteria:** Standardized implementations of $C_{stmt}, C_{branch}, C_{func}, C_{diff}, C_{pair}, C_{sub}, D_{exec}, D_{dist}, D_{info}, A_{comp}$.
- **Noether Meta-patterns:** Grounded in mathematical symmetry ($m_{mono}, m_{conv}, m_{inv}, m_{adj}, m_{rev}$).
- **Random-Effects Meta-Analysis:** Cross-subject synthesis via the DerSimonian-Laird model with Fisher $z$-transformations and Higgins' $I^2$ heterogeneity testing.
- **CI/CD Quality Gatekeeper:** Enforces dual acceptance criteria ($C_{stmt} \ge 85\% \land C_{diff} \ge 70\%$) to eliminate *Common Path Blindness* in production pipelines.

---

## Installation

```bash
git clone https://github.com/png261/mteval.git
cd mteval
pip install -e .
```

---

## Quick Start CLI

### 1. Download Benchmark Datasets from Zenodo
```bash
# Download and unpack all benchmark datasets into ~/.cache/mteval/
mteval dataset download

# List locally cached subjects
mteval dataset list

# Verify integrity of a cached subject against its SHA-256 manifest
mteval dataset verify pocketfft
```

### 2. Evaluate Adequacy Criteria
```bash
# List all registered adequacy criteria
mteval metrics

# Evaluate differential coverage on a subject with suite size k=50
mteval evaluate --subject pocketfft --metric C_diff --suite-size 50
```

### 3. Run CI/CD Quality Gatekeeper
```bash
# Check if a pull request test suite passes dual acceptance criteria
mteval gatekeeper --stmt 0.88 --diff 0.74 --noether m_conv --noether m_mono --noether m_rev
```

---

## Python API Usage

```python
import mteval
import numpy as np

# Load a benchmark subject (automatically cached from Zenodo if missing)
subject = mteval.load_subject("pocketfft")
print(subject)
# <Subject: pocketfft (MRs: 9, Mutants: 35, Telemetry: ['elements', 'outputs', 'distances', 'spectra'])>

# Evaluate differential coverage on a test suite
test_suite = np.array([0, 1, 5, 12, 24])
score = subject.evaluate_metric("C_diff", test_suite)
print(f"Differential Coverage: {score:.2%}")

# Evaluate all 7 metrics simultaneously
all_scores = subject.evaluate_all_metrics(test_suite)
for metric, val in all_scores.items():
    print(f"  {metric:10s}: {val:.4f}")
```

---

## Implementing a Custom Metric

You can introduce and evaluate any new test adequacy criterion in seconds using the `@register_metric` decorator:

```python
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric

@register_metric("C_custom", category="custom")
class CustomAdequacyMetric(BaseAdequacyMetric):
    def compute(self, suite_indices: np.ndarray, telemetry: dict) -> float:
        elements = telemetry.get("elements")
        # Custom metric computation logic...
        return float(np.mean(elements[suite_indices] > 0))
```

---

## Running Unit Tests

```bash
pytest tests/ -v
```

---

## License

This project is licensed under the Apache 2.0 License - see the [LICENSE](LICENSE) file for details.
