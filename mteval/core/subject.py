"""
Benchmark Subject abstraction loading metadata, mutants, real defects, and telemetry.
"""

from pathlib import Path
import json
import warnings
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
            try:
                cached_dir = get_subject_dir(subject_path_or_id)
            except ValueError as e:  # not a directory and not a valid subject id
                raise SubjectNotFoundError(f"Subject '{subject_path_or_id}' not found: {e}")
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
        if not self.pairs:  # datasets may ship only the line-delimited stream
            self.pairs = self._load_jsonl("pairs.jsonl")

        # Load telemetry
        telemetry_dir = self.path / "telemetry" if (self.path / "telemetry").exists() else self.path
        self.telemetry = load_telemetry(telemetry_dir)
        self._annotate_pairs()
        self._annotate_mutants()

    def _pool_size(self) -> int:
        elements = self.telemetry.get("elements")
        if elements is not None:
            return len(elements)
        return len(self.pairs) if isinstance(self.pairs, list) else 0

    def _annotate_pairs(self) -> None:
        """Expose the MR label of every pair as telemetry['mr_ids'] (aligned with pair indices)."""
        n_pool = self._pool_size()
        if n_pool == 0 or not isinstance(self.pairs, list) or not self.pairs:
            return
        mr_ids = [None] * n_pool
        for pos, pair in enumerate(self.pairs):
            if not isinstance(pair, dict) or pair.get("mr") is None:
                continue
            try:
                idx = int(pair.get("id", pos))
            except (TypeError, ValueError):
                idx = pos
            if 0 <= idx < n_pool:
                mr_ids[idx] = str(pair["mr"])
        if all(m is not None for m in mr_ids):
            self.telemetry["mr_ids"] = np.array(mr_ids)

    def _mutant_records(self) -> List[Dict[str, Any]]:
        records = list(self.mutants.values()) if isinstance(self.mutants, dict) else list(self.mutants or [])
        records = [r for r in records if isinstance(r, dict)]
        # Some subjects keep only counts in mutants_all.json and the kill lists in mutants/NNNN.json.
        if records and not any("kills" in r or "killing_tests" in r for r in records):
            per_file = {}
            mut_dir = self.path / "mutants"
            if mut_dir.is_dir():
                for f in sorted(mut_dir.glob("*.json")):
                    try:
                        with open(f, "r", encoding="utf-8") as fh:
                            rec = json.load(fh)
                    except Exception:
                        continue
                    if isinstance(rec, dict) and "kills" in rec:
                        per_file[rec.get("mid", rec.get("id"))] = rec
            if per_file:
                records = [per_file.get(r.get("mid", r.get("id")), r) for r in records]
        return records

    def _annotate_mutants(self) -> None:
        """
        Expose mutation results to metrics:
          telemetry['kill_matrix']   bool (n_mutants, n_pairs): pair violates its MR on the mutant
          telemetry['crash_matrix']  bool (n_mutants, n_pairs): pair crashes / times out on the mutant
          telemetry['mutant_valid']  bool (n_mutants,): mutant compiled and was executed
          telemetry['mutant_ids']    array (n_mutants,) of mutant identifiers
          telemetry['minimal_mask']  bool (n_mutants,): mutant is in the minimal (subsumption) set
        """
        n_pool = self._pool_size()
        records = self._mutant_records()
        if n_pool == 0 or not records:
            return
        n_mut = len(records)
        kill = np.zeros((n_mut, n_pool), dtype=bool)
        crash = np.zeros((n_mut, n_pool), dtype=bool)
        valid = np.ones(n_mut, dtype=bool)
        ids = []
        for row, rec in enumerate(records):
            ids.append(str(rec.get("id", rec.get("mid", rec.get("mutant_id", row)))))
            if str(rec.get("status", "")).lower() in {"nocompile", "invalid", "error", "compile_error"}:
                valid[row] = False
            for key, target in (("kills", kill), ("killing_tests", kill), ("crashes", crash), ("timeouts", crash)):
                for p in rec.get(key, []) or []:
                    try:
                        p = int(p)
                    except (TypeError, ValueError):
                        continue
                    if 0 <= p < n_pool:
                        target[row, p] = True
        self.telemetry["kill_matrix"] = kill
        self.telemetry["crash_matrix"] = crash
        self.telemetry["mutant_valid"] = valid
        self.telemetry["mutant_ids"] = np.array(ids)

        subsumption = self._load_first_available(["mutant_subsumption.json"], default={})
        minimal = subsumption.get("minimal_mutants") if isinstance(subsumption, dict) else None
        if minimal:
            minimal_ids = {str(m) for m in minimal}
            self.telemetry["minimal_mask"] = np.array([i in minimal_ids for i in ids], dtype=bool)

    def _load_jsonl(self, filename: str) -> List[Dict[str, Any]]:
        fpath = self.path / filename
        if not fpath.exists():
            return []
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                return [json.loads(line) for line in f if line.strip()]
        except Exception as e:
            warnings.warn(f"Ignoring unreadable {fpath}: {e}", RuntimeWarning, stacklevel=2)
            return []

    def _load_first_available(self, filenames: List[str], default: Any) -> Any:
        for fname in filenames:
            fpath = self.path / fname
            if fpath.exists():
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        return json.load(f)
                except Exception as e:  # corrupt file: do not pretend the subject has no such data
                    warnings.warn(f"Ignoring unreadable {fpath}: {e}", RuntimeWarning, stacklevel=2)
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
