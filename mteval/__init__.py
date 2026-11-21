"""
MTEval: A Multi-Scale Benchmark and Empirical Evaluation Framework for Metamorphic Testing.
"""

__version__ = "1.2.0"

from pathlib import Path
from typing import Optional, List
import numpy as np

from mteval.core.subject import Subject
from mteval.metrics.base import list_metrics, get_metric
from mteval.data_loader.cache import is_subject_cached, list_cached_subjects
from mteval.data_loader.zenodo import ZenodoClient
from mteval.meta_analysis.random_effects import dersimonian_laird_meta_analysis
from mteval.gatekeeper.checker import check_adequacy_gate

def load_subject(subject_id: str, auto_download: bool = True, token: Optional[str] = None) -> Subject:
    """
    Load a benchmark subject by ID (e.g., 'pocketfft', 'lapack', 'petsc').
    If not present in local cache and auto_download=True, downloads from Zenodo.
    """
    if not is_subject_cached(subject_id) and auto_download:
        client = ZenodoClient(token=token)
        client.fetch_subject(subject_id)
    return Subject(subject_id)

def evaluate(subject_id: str, metric_name: str, suite_indices: np.ndarray) -> float:
    """Convenience helper to evaluate a metric on a subject's test suite."""
    subj = load_subject(subject_id)
    return subj.evaluate_metric(metric_name, suite_indices)

__all__ = [
    "__version__",
    "Subject",
    "load_subject",
    "evaluate",
    "list_metrics",
    "get_metric",
    "list_cached_subjects",
    "check_adequacy_gate",
    "dersimonian_laird_meta_analysis",
]
