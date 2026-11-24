"""
Dynamic and Information-Theoretic Diversity criteria (D_exec, D_dist, D_info, A_comp).
"""

from typing import Dict, Any
import numpy as np
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.metrics.coverage import StatementCoverage
from mteval.metrics.differential import DifferentialCoverage

@register_metric("D_exec", category="diversity")
class ExecutionDiversity(BaseAdequacyMetric):
    """Execution Profile Diversity (variance of frequency hit counts across tests)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0 or len(suite_indices) <= 1:
            return 0.0
            
        selected = elements[suite_indices]
        if selected.ndim > 2:
            selected = selected.reshape(len(suite_indices), -1)
            
        # Log2 hit-count transformation to dampen high-frequency loops
        log_counts = np.log2(selected.astype(float) + 1.0)
        # Compute mean standard deviation across all blocks
        std_devs = np.std(log_counts, axis=0)
        return float(np.mean(std_devs) / (np.max(std_devs) + 1e-9))

@register_metric("D_dist", category="diversity")
class DistanceDiversity(BaseAdequacyMetric):
    """Geometric Diversity (mean pairwise distance between test execution vectors)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        distances = telemetry.get("distances")
        if distances is not None:
            # Submatrix of distances among selected suite items
            sub_dist = distances[np.ix_(suite_indices, suite_indices)]
            n = len(suite_indices)
            if n <= 1:
                return 0.0
            # Exclude diagonal (distance to self = 0)
            off_diag = sub_dist[~np.eye(n, dtype=bool)]
            return float(np.mean(off_diag)) if len(off_diag) > 0 else 0.0

        # Fallback: compute directly from elements
        elements = telemetry.get("elements")
        if elements is None or len(suite_indices) <= 1:
            return 0.0
        selected = elements[suite_indices].reshape(len(suite_indices), -1).astype(float)
        # Mean cosine or normalized Euclidean distance
        diffs = selected[:, None, :] - selected[None, :, :]
        dist_matrix = np.linalg.norm(diffs, axis=-1)
        n = len(suite_indices)
        off_diag = dist_matrix[~np.eye(n, dtype=bool)]
        return float(np.mean(off_diag) / (np.max(dist_matrix) + 1e-9))

@register_metric("D_info", category="diversity")
class InformationDiversity(BaseAdequacyMetric):
    """Information-Theoretic Diversity (Shannon Entropy of execution frequency distribution)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        elements = telemetry.get("elements")
        if elements is None or len(elements) == 0 or len(suite_indices) == 0:
            return 0.0
            
        selected = elements[suite_indices]
        if selected.ndim > 2:
            selected = selected.reshape(len(suite_indices), -1)
            
        total_counts = np.sum(selected, axis=0).astype(float)
        total_sum = np.sum(total_counts)
        if total_sum == 0:
            return 0.0
            
        # Probability distribution over executed blocks
        probs = total_counts[total_counts > 0] / total_sum
        entropy = -np.sum(probs * np.log2(probs))
        max_entropy = np.log2(len(total_counts)) if len(total_counts) > 1 else 1.0
        return float(entropy / max_entropy)

@register_metric("A_comp", category="diversity")
class CompositeAdequacy(BaseAdequacyMetric):
    """Harmonic Composite Adequacy: Balances Structural Coverage (C_diff) and Information Entropy (D_info)."""
    
    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        c_diff = DifferentialCoverage().compute(suite_indices, telemetry)
        d_info = InformationDiversity().compute(suite_indices, telemetry)
        if (c_diff + d_info) == 0:
            return 0.0
        # Harmonic mean (F1-style)
        return float(2.0 * (c_diff * d_info) / (c_diff + d_info))
