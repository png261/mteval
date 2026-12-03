"""distance metrics (one module per metric)."""

from mteval.metrics.distance.bcmd import BCMD  # noqa: F401  (registers bcmd)
from mteval.metrics.distance.bfhd import BFHD  # noqa: F401  (registers bfhd)
from mteval.metrics.distance.bfmd import BFMD  # noqa: F401  (registers bfmd)
from mteval.metrics.distance.ed_cosine import EDCosine, EDCosineMax  # noqa: F401  (registers ed_cosine)
from mteval.metrics.distance.ed_edit import EDEdit, EDEditMax  # noqa: F401  (registers ed_edit)
from mteval.metrics.distance.ed_jaccard import EDJaccard, EDJaccardMax  # noqa: F401  (registers ed_jaccard)
from mteval.metrics.distance.ed_weighted import EDWeighted, EDWeightedMax  # noqa: F401  (registers ed_weighted)
from mteval.metrics.distance.scmd import SCMD  # noqa: F401  (registers scmd)
from mteval.metrics.distance.sfhd import SFHD  # noqa: F401  (registers sfhd)
from mteval.metrics.distance.sfmd import SFMD  # noqa: F401  (registers sfmd)

__all__ = ["BCMD", "BFHD", "BFMD", "EDCosine", "EDCosineMax", "EDEdit", "EDEditMax", "EDJaccard", "EDJaccardMax", "EDWeighted", "EDWeightedMax", "SCMD", "SFHD", "SFMD"]
