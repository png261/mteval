"""
Benchmark Subject abstraction loading metadata, mutants, real defects, and telemetry.
"""

from pathlib import Path
import json
from typing import Dict, Any, List, Optional
import numpy as np

from mteval.exceptions import SubjectNotFoundError
from mteval.data_loader.cache import get_subject_dir
from mteval.telemetry.reader import load_telemetry
from mteval.metrics.base import get_metric

class Subject:
    """Represents a scientific software system under metamorphic evaluation."""
    
    def __init__(self, subject_path_or_id: str):
        # Resolve path: either a direct directory or lookup in local cache
        p = Path(subject_path_or_id)
        if p.exists() and p.is_dir():
            self.path = p
            self.subject_id = p.name.lower()
        else:
            cached_dir = get_subject_dir(subject_path_or_id)
            if not cached_dir.exists():
                raise SubjectNotFoundError(
                    f"Subject '{subject_path_or_id}' not found at {p} or in cache {cached_dir}."
                )
            self.path = cached_dir
            self.subject_id = subject_path_or_id.lower()

        # Load metadata
        self.config = self._load_first_available(["config.json", "subject_meta.json"], default={})
        self.name = self.config.get("name", self.subject_id)
        self.mrs = self._load_first_available(["mrs.json", "mr_spec.json"], default=self.config.get("mrs", []))
        self.mutants = self._load_first_available(["mutants.json", "mutants_all.json"], default=[])
        self.real_defects = self._load_first_available(["real_defects.json", "realbugs.json", "defect.json"], default=[])
        self.pairs = self._load_first_available(["pairs.json"], default=[])

        # Load telemetry
        telemetry_dir = self.path / "telemetry" if (self.path / "telemetry").exists() else self.path
        self.telemetry = load_telemetry(telemetry_dir)

    def _load_first_available(self, filenames: List[str], default: Any) -> Any:
        for fname in filenames:
            fpath = self.path / fname
            if fpath.exists():
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        return json.load(f)
                except Exception:
                    pass
        return default

    @property
    def num_mutants(self) -> int:
        return len(self.mutants) if isinstance(self.mutants, list) else len(self.mutants.keys())

    @property
    def num_mrs(self) -> int:
        return len(self.mrs)

    def evaluate_metric(self, metric_name: str, suite_indices: np.ndarray) -> float:
        """Evaluate a specific adequacy metric on a test suite for this subject."""
        metric = get_metric(metric_name)
        return metric.compute(suite_indices, self.telemetry)

    def evaluate_all_metrics(self, suite_indices: np.ndarray, metric_names: Optional[List[str]] = None) -> Dict[str, float]:
        """Evaluate multiple metrics on a test suite."""
        from mteval.metrics.base import list_metrics
        names = metric_names or list_metrics()
        results = {}
        for m in names:
            results[m] = self.evaluate_metric(m, suite_indices)
        return results

    def __repr__(self) -> str:
        return f"<Subject: {self.subject_id} (MRs: {self.num_mrs}, Mutants: {self.num_mutants}, Telemetry: {list(self.telemetry.keys())})>"
