"""Common Path Coverage (cov_common / C_common): the same quantity as C_pair, under the name used for baselines."""

from mteval.metrics.base import register_metric
from mteval.metrics.differential.c_pair import PairCoverage
from mteval.provenance import novel


@register_metric("cov_common", category="baseline_coverage", source=novel("same quantity as C_pair; kept as a baseline name"))
@register_metric("C_common", category="baseline_coverage", source=novel("same quantity as C_pair; kept as a baseline name"))
class CommonPathMetric(PairCoverage):
    """Common Path Coverage (cov_common / C_common): |U (Cov(t_src) ∩ Cov(t_fol))| / N_entities. Identical to C_pair. NaN when paired data is missing."""
