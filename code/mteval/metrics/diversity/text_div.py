"""Text diversity of the suite's pairs (Giramata et al., AITest 2025, Sec. IV-B).

Only the model-free components of the paper's diversity score apply to program inputs:

* TD_tfidf   (CS):  D_i = 1 - cos(TF-IDF(source_i), TF-IDF(follow-up_i))
* TD_lexical (LD):  D_i = |unique words in source_i and follow-up_i| / |words in both|

Suite score = mean of D_i over its pairs (the paper's sum_i D_i / n). TF-IDF reproduces sklearn's
TfidfVectorizer defaults (lowercase, token pattern \\b\\w\\w+\\b, smooth idf, l2 norm), fitted on the
two documents of the pair. A pair whose two texts have no tokens scores 0. Reads telemetry['inputs'].
"""

import math
import re
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from mteval.metrics._common import cache
from mteval.metrics.base import BaseAdequacyMetric, register_metric
from mteval.references import GIRAMATA_CS, GIRAMATA_LD, HUI15_LEV

_TOKEN = re.compile(r"(?u)\b\w\w+\b")


def tokens(text: str) -> List[str]:
    return _TOKEN.findall(text.lower())


def tfidf_cosine_distance(a: str, b: str) -> float:
    """1 - cosine of the sklearn-default TF-IDF vectors of a and b, fitted on [a, b]."""
    ta, tb = Counter(tokens(a)), Counter(tokens(b))
    if not ta and not tb:
        return 0.0
    if not ta or not tb:
        return 1.0
    vocab = set(ta) | set(tb)
    idf = {t: math.log((1 + 2) / (1 + (t in ta) + (t in tb))) + 1.0 for t in vocab}
    va = {t: ta[t] * idf[t] for t in ta}
    vb = {t: tb[t] * idf[t] for t in tb}
    dot = sum(va[t] * vb[t] for t in va.keys() & vb.keys())
    na, nb = math.sqrt(sum(v * v for v in va.values())), math.sqrt(sum(v * v for v in vb.values()))
    return float(1.0 - dot / (na * nb))


def lexical_diversity(a: str, b: str) -> float:
    """|unique words of a and b together| / |total words of a and b|."""
    words = tokens(a) + tokens(b)
    return float(len(set(words)) / len(words)) if words else 0.0


def _per_pair(telemetry: Dict[str, Any], key: str, fn) -> Optional[np.ndarray]:
    c = cache(telemetry)
    if key not in c:
        inputs: Optional[List[Tuple[str, str]]] = telemetry.get("inputs")
        c[key] = None if inputs is None else np.array([fn(a, b) for a, b in inputs], dtype=float)
    return c[key]


class _TextDiversity(BaseAdequacyMetric):
    _key = ""
    _fn = staticmethod(lambda a, b: 0.0)

    def compute(self, suite_indices: np.ndarray, telemetry: Dict[str, Any]) -> float:
        d = _per_pair(telemetry, self._key, self._fn)
        if d is None:
            return float("nan")
        sel = d[np.asarray(suite_indices, dtype=np.intp)]
        return float(sel.mean()) if sel.size else 0.0


@register_metric("TD_tfidf", category="input_diversity", source=GIRAMATA_CS)
class TextDiversityTfidf(_TextDiversity):
    """Mean over the suite's pairs of 1 - TF-IDF cosine similarity between source and follow-up input."""
    _key = "td_tfidf"
    _fn = staticmethod(tfidf_cosine_distance)


@register_metric("TD_lexical", category="input_diversity", source=GIRAMATA_LD)
class TextDiversityLexical(_TextDiversity):
    """Mean over the suite's pairs of unique-word share of source + follow-up input."""
    _key = "td_lexical"
    _fn = staticmethod(lexical_diversity)


def levenshtein_distance(a: str, b: str) -> float:
    """Normalised Levenshtein distance in [0, 1] (rapidfuzz); two empty texts give 0."""
    from rapidfuzz.distance import Levenshtein
    return float(Levenshtein.normalized_distance(a, b))


@register_metric("TD_levenshtein", category="input_diversity", source=HUI15_LEV)
class TextDiversityLevenshtein(_TextDiversity):
    """Mean over the suite's pairs of the normalised edit distance between source and follow-up input."""
    _key = "td_levenshtein"
    _fn = staticmethod(levenshtein_distance)
