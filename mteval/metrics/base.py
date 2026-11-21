"""
Base interface and plugin registry for Test Adequacy Criteria.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Type, List
import numpy as np

from mteval.exceptions import MetricNotFoundError

METRIC_REGISTRY: Dict[str, Type["BaseAdequacyMetric"]] = {}

def register_metric(name: str, category: str = "custom"):
    """Decorator to register a new adequacy metric into the MTEval engine."""
    def decorator(cls: Type["BaseAdequacyMetric"]):
        METRIC_REGISTRY[name] = cls
        cls.name = name
        cls.category = category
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

    @abstractmethod
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        """
        Compute adequacy score for a test suite on a given subject's telemetry.
        :param suite_indices: 1D array of selected test case indices.
        :param telemetry: Dictionary of telemetry arrays ('elements', 'outputs', 'distances').
        :return: Metric value normalized between 0.0 and 1.0 (or standard score).
        """
        pass
