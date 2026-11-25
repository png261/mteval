"""Point-biserial correlation between the score and the binary outcome"""

from scipy import stats
from mteval.meta_metrics.base import MetaMetric, register
from mteval.references import JUST14_PB
from mteval.meta_metrics._common import as_arrays, detected_label, is_constant, nan0


def point_biserial(scores, faults) -> float:
    """
    Point-biserial correlation between the score and the binary outcome "suite detected a fault"
    (Pearson on a 0/1 variable). Used by Just et al. (FSE 2014) because real-fault detection is
    dichotomous. Bounded well below 1 (about 0.8 even for a balanced outcome, lower as it
    becomes imbalanced; Chen et al. 2020, Sec. 5.2). 0.0 if every suite has the same outcome.
    """
    s, f = as_arrays(scores, faults)
    lab = detected_label(f)
    if is_constant(s) or lab.all() or not lab.any():
        return 0.0
    return nan0(stats.pointbiserialr(lab, s).statistic)


register(MetaMetric("point_biserial", "binary_outcome", lambda s, f, z: point_biserial(s, f), True,
    source=JUST14_PB, description="Pearson between score and 'detected a fault' (Just et al. 2014)"))
