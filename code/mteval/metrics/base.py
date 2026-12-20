"""
Base interface and plugin registry for Test Adequacy Criteria.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Type, List, TypedDict
import numpy as np

from mteval.exceptions import MetricNotFoundError
from mteval.provenance import Source

class Telemetry(TypedDict, total=False):
    """The telemetry keys metrics read (see mteval/metrics/_common.py for the array layouts).

    Documentation type: ``compute`` still accepts any mapping, so plugins can add keys. A metric
    returns NaN (with a warning) when a key it needs is absent.
    """
    lines: Any          # (n_pairs, 2, n_lines) hit counts, arm 0 = source, arm 1 = follow-up
    branches: Any       # same layout, branch outcomes
    functions: Any      # same layout, functions
    elements: Any       # legacy line-level data
    distances: Any      # (n, n) pairwise distance matrix
    traces: Any         # per-pair (source, follow-up) event sequences, for ED_edit
    kill_matrix: Any    # bool (n_mutants, n_pairs): MR violated on the mutant
    crash_matrix: Any   # bool (n_mutants, n_pairs): crash / timeout
    mutant_valid: Any   # bool (n_mutants,)
    minimal_mask: Any   # bool (n_mutants,): minimal (subsumption) mutants
    mr_ids: Any         # (n_pairs,) MR label of each pair
    ground_truth_pairs: Any  # bool (n_pairs,): kills of the pair count in the ground truth (False: Z3 SAE pairs)
    source_ids: Any     # (n_pairs,) source-input id of each pair (k-MR metrics)
    mr_evaluated: Any   # bool (n_pairs,): the MR check ran


METRIC_REGISTRY: Dict[str, Type["BaseAdequacyMetric"]] = {}

def register_metric(name: str, category: str = "custom", source: Optional[Source] = None):
    """Decorator to register a new adequacy metric into the MTEval engine.

    ``source`` records which paper the metric implements (see :mod:`mteval.provenance`).
    It is optional here so that user plugins can register freely, but every metric shipped
    in this package must declare one (enforced by tests/test_registry.py).
    A name can only be registered once; one class may carry several names (aliases).
    """
    def decorator(cls: Type["BaseAdequacyMetric"]):
        if name in METRIC_REGISTRY and METRIC_REGISTRY[name] is not cls:
            raise ValueError(f"metric '{name}' is already registered by {METRIC_REGISTRY[name].__module__}")
        METRIC_REGISTRY[name] = cls
        cls.name = name  # with stacked aliases the outermost decorator wins (as before)
        cls.category = category
        if source is not None:
            cls.source = source
        return cls
    return decorator

def get_metric(name: str) -> "BaseAdequacyMetric":
    """Retrieve an instantiated metric calculator by name."""
    if name not in METRIC_REGISTRY:
        raise MetricNotFoundError(f"Metric '{name}' not found. Available: {list_metrics()}")
    return METRIC_REGISTRY[name]()

def list_metrics() -> List[str]:
    """Return all currently registered metric names."""
    return sorted(list(METRIC_REGISTRY.keys()))

class BaseAdequacyMetric(ABC):
    """Abstract Base Class for all Test Adequacy Criteria."""
    name: str = "base"
    category: str = "base"
    source: Optional[Source] = None

    @abstractmethod
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        """
        Compute adequacy score for a test suite on a given subject's telemetry.
        :param suite_indices: 1D array of selected test case indices.
        :param telemetry: Dictionary of telemetry arrays ('elements', 'outputs', 'distances').
        :return: Metric value normalized between 0.0 and 1.0 (or standard score).
        """
        pass
