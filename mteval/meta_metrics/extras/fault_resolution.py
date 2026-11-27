"""Summary of how informative the fault vector is: distinct values and the tau cap."""

from typing import Dict
import numpy as np
from mteval.meta_metrics._common import as_arrays
from mteval.meta_metrics.extras.max_attainable_tau import max_attainable_tau


def fault_resolution(faults) -> Dict[str, float]:
    """Summary of how informative the fault vector is: distinct values and the tau cap."""
    (f,) = as_arrays(faults)
    return {"n_suites": float(len(f)),
            "distinct_values": float(len(np.unique(np.round(f, 12)))),
            "max_attainable_tau": max_attainable_tau(f)}
