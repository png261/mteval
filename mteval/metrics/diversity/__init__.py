"""diversity metrics (one module per metric)."""

from mteval.metrics.diversity.a_comp import CompositeAdequacy  # noqa: F401  (registers a_comp)
from mteval.metrics.diversity.d_dist import DistanceDiversity  # noqa: F401  (registers d_dist)
from mteval.metrics.diversity.d_exec import ExecutionDiversity  # noqa: F401  (registers d_exec)
from mteval.metrics.diversity.d_info import InformationDiversity  # noqa: F401  (registers d_info)
from mteval.metrics.diversity.mr_div import MRDiversity  # noqa: F401  (registers mr_div)
from mteval.metrics.diversity.text_div import TextDiversityLevenshtein, TextDiversityLexical, TextDiversityTfidf  # noqa: F401  (TD_*)
from mteval.metrics.diversity.tsdm import TestSetDiameter  # noqa: F401  (registers TSDm)

__all__ = ["CompositeAdequacy", "DistanceDiversity", "ExecutionDiversity", "InformationDiversity", "MRDiversity",
           "TestSetDiameter", "TextDiversityLevenshtein", "TextDiversityLexical", "TextDiversityTfidf"]
