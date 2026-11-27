"""Meta-metric record and registry.

Every module under ``mteval.meta_metrics.<group>/`` defines one meta-metric function and
registers it here with :func:`register`.
"""

from dataclasses import dataclass
from typing import Callable, Dict, Optional

import numpy as np

from mteval.provenance import Source


# (scores, faults, sizes_or_None) -> value
MetaMetricFunc = Callable[[np.ndarray, np.ndarray, Optional[np.ndarray]], float]


@dataclass(frozen=True)
class MetaMetric:
    name: str
    group: str
    func: MetaMetricFunc
    higher_is_better: bool
    needs_sizes: bool = False
    uses_faults: bool = True
    description: str = ""
    source: Optional[Source] = None  # which paper this implements (see mteval.provenance)


META_METRICS: Dict[str, MetaMetric] = {}


def register(meta_metric: MetaMetric) -> MetaMetric:
    """Add a meta-metric to :data:`META_METRICS` (names must be unique)."""
    if meta_metric.name in META_METRICS:
        raise ValueError(f"meta-metric '{meta_metric.name}' is already registered")
    META_METRICS[meta_metric.name] = meta_metric
    return meta_metric
