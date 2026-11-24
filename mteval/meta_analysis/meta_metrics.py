"""
Meta-metrics: statistics that judge how good an *adequacy metric* is.

Setting
-------
We have ``n`` test suites. For each suite we know

* ``scores``  - the adequacy score a metric (C_stmt, C_diff, ...) gave the suite,
* ``faults``  - how effective the suite really is (mutation score or real-defect score),
* ``sizes``   - optional, the number of test pairs in the suite (a classic confounder:
                bigger suites score higher on almost any metric *and* catch more faults).

A meta-metric turns ``(scores, faults[, sizes])`` into one number that says
"how well does this adequacy metric predict fault detection".

Every function here is pure (no I/O, no global state) and returns ``0.0`` (or the
neutral value documented in the docstring) for degenerate input such as a constant
score vector, so callers never have to special-case NaN.

The public entry point is :func:`evaluate_all`, driven by the :data:`META_METRICS`
registry, which also records for each meta-metric its group, direction and whether
it needs ``sizes``.
"""

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

import math
import numpy as np
from scipy import stats

_EPS = 1e-9


# --------------------------------------------------------------------------- helpers
def _as_arrays(*arrays) -> List[np.ndarray]:
    out = [np.asarray(a, dtype=float).ravel() for a in arrays]
    n = len(out[0])
    if any(len(a) != n for a in out):
        raise ValueError("all inputs must have the same length")
    return out


def _is_constant(a: np.ndarray) -> bool:
    return len(a) < 2 or float(np.std(a)) < _EPS


def _nan0(v: float) -> float:
    return 0.0 if (v is None or np.isnan(v)) else float(v)


def _a12(x: np.ndarray, y: np.ndarray) -> float:
    """Vargha-Delaney A12 = P(X > Y) + 0.5 P(X = Y) = U1 / (n_x n_y) (scipy Mann-Whitney U).
    Also the ROC AUC when x are the positives' scores and y the negatives'."""
    return float(stats.mannwhitneyu(x, y).statistic / (len(x) * len(y)))


# ------------------------------------------------------ 1. association (score vs faults)
def kendall_tau(x, y) -> Tuple[float, float]:
    """Kendall tau-b (tie-corrected) and two-sided p-value. (0.0, 1.0) if degenerate."""
    x, y = _as_arrays(x, y)
    if _is_constant(x) or _is_constant(y):
        return 0.0, 1.0
    res = stats.kendalltau(x, y)
    return _nan0(res[0]), (1.0 if np.isnan(res[1]) else float(res[1]))


def spearman_rho(x, y) -> Tuple[float, float]:
    """Spearman rank correlation and two-sided p-value. (0.0, 1.0) if degenerate."""
    x, y = _as_arrays(x, y)
    if _is_constant(x) or _is_constant(y):
        return 0.0, 1.0
    res = stats.spearmanr(x, y)
    return _nan0(res[0]), (1.0 if np.isnan(res[1]) else float(res[1]))


def pearson_r(x, y) -> Tuple[float, float]:
    """Pearson linear correlation and its real two-sided p-value. (0.0, 1.0) if degenerate."""
    x, y = _as_arrays(x, y)
    if _is_constant(x) or _is_constant(y):
        return 0.0, 1.0
    res = stats.pearsonr(x, y)
    return _nan0(res[0]), (1.0 if np.isnan(res[1]) else float(res[1]))


def distance_correlation(x, y) -> float:
    """
    Distance correlation (Szekely et al. 2007), in [0, 1]; detects non-linear dependence.
    This is the plain (biased) V-statistic, so it is > 0 even for independent data when
    n is small. Compare against a null baseline before reading its absolute value.
    """
    x, y = _as_arrays(x, y)
    n = len(x)
    if n < 4 or _is_constant(x) or _is_constant(y):
        return 0.0
    a = np.abs(x[:, None] - x[None, :])
    b = np.abs(y[:, None] - y[None, :])
    A = a - a.mean(axis=0)[None, :] - a.mean(axis=1)[:, None] + a.mean()
    B = b - b.mean(axis=0)[None, :] - b.mean(axis=1)[:, None] + b.mean()
    dcov2 = float(np.sum(A * B)) / (n * n)
    dvx = float(np.sum(A * A)) / (n * n)
    dvy = float(np.sum(B * B)) / (n * n)
    if dcov2 <= 0 or dvx * dvy <= 1e-24:
        return 0.0
    return float(np.clip(math.sqrt(dcov2 / math.sqrt(dvx * dvy)), 0.0, 1.0))


def mutual_information(x, y, bins: int = 10) -> float:
    """
    Histogram estimate of mutual information I(X;Y) in bits. Biased upward for small n
    (independent data still gives I > 0), so compare against a null baseline.
    """
    x, y = _as_arrays(x, y)
    if _is_constant(x) or _is_constant(y):
        return 0.0
    c_xy, _, _ = np.histogram2d(x, y, bins=bins)
    p_xy = c_xy / c_xy.sum()
    # I(X;Y) = H(X) + H(Y) - H(X,Y)
    mi = (stats.entropy(p_xy.sum(axis=1), base=2) + stats.entropy(p_xy.sum(axis=0), base=2)
          - stats.entropy(p_xy.ravel(), base=2))
    return float(max(0.0, mi))


# ---------------------------------------------------- 2. confounder (suite size) control
def _partial(r_xy: float, r_xz: float, r_yz: float) -> float:
    denom = math.sqrt(max(1e-12, (1.0 - r_xz ** 2) * (1.0 - r_yz ** 2)))
    return float(np.clip((r_xy - r_xz * r_yz) / denom, -1.0, 1.0))


def partial_spearman(x, y, z) -> float:
    """Spearman correlation of x and y after removing the rank-linear effect of z (size)."""
    x, y, z = _as_arrays(x, y, z)
    if _is_constant(x) or _is_constant(y):
        return 0.0
    if _is_constant(z):  # nothing to control for
        return spearman_rho(x, y)[0]
    return _partial(spearman_rho(x, y)[0], spearman_rho(x, z)[0], spearman_rho(y, z)[0])


def partial_kendall(x, y, z) -> float:
    """Kendall partial correlation (Kendall 1942) of x and y given z (size)."""
    x, y, z = _as_arrays(x, y, z)
    if _is_constant(x) or _is_constant(y):
        return 0.0
    if _is_constant(z):
        return kendall_tau(x, y)[0]
    return _partial(kendall_tau(x, y)[0], kendall_tau(x, z)[0], kendall_tau(y, z)[0])


def kendall_by_size(x, y, sizes, min_group: int = 5) -> Dict[float, float]:
    """
    Kendall tau per suite size, as reported by Inozemtseva & Holmes (ICSE 2014): one
    correlation for each fixed suite size (they report these per size / as ranges, not
    averaged). Groups smaller than ``min_group`` or with constant scores/faults are skipped.
    """
    x, y, s = _as_arrays(x, y, sizes)
    out: Dict[float, float] = {}
    for size in np.unique(s):
        m = s == size
        if m.sum() < min_group or _is_constant(x[m]) or _is_constant(y[m]):
            continue
        out[float(size)] = kendall_tau(x[m], y[m])[0]
    return out


def fixed_size_kendall(x, y, sizes, min_group: int = 5) -> float:
    """
    Kendall tau computed *inside* groups of equal suite size, then averaged weighted by
    group size. The per-size taus follow the fixed-size-suites design of Inozemtseva &
    Holmes (ICSE 2014); the weighted *average* is this project's one-number summary (the
    paper reports per-size values - see :func:`kendall_by_size`). Opposite-sign groups can
    cancel out, so inspect :func:`kendall_by_size` before interpreting a value near 0.
    Chen et al. (ASE 2020) call size stratification a crude approximation of partial
    correlation. Returns 0.0 if no group qualifies.
    """
    x, y, s = _as_arrays(x, y, sizes)
    num = den = 0.0
    for size in np.unique(s):
        m = s == size
        if m.sum() < min_group or _is_constant(x[m]) or _is_constant(y[m]):
            continue
        num += m.sum() * kendall_tau(x[m], y[m])[0]
        den += m.sum()
    return float(num / den) if den > 0 else 0.0


def incremental_r2(scores, faults, sizes) -> float:
    """
    Extra variance in fault detection explained by the metric *beyond suite size*:
    R2(rank(faults) ~ rank(size) + rank(score)) - R2(rank(faults) ~ rank(size)).
    This follows the regression option Chen et al. (ASE 2020, Sec. 5.1) suggest for measuring
    the "additional predictive power" of adequacy beyond size (their own main analysis, Sec. 6,
    compares against equal-size random baselines). Ranks are this project's choice, for
    robustness to non-linearity and ties.
    0 = the metric adds nothing once size is known; it cannot be negative.
    """
    s, f, z = _as_arrays(scores, faults, sizes)
    if _is_constant(s) or _is_constant(f):
        return 0.0
    rf, rs = stats.rankdata(f), stats.rankdata(s)
    rz = stats.rankdata(z) if not _is_constant(z) else np.zeros_like(z)

    import statsmodels.api as sm

    def r2(X):
        design = sm.add_constant(np.column_stack(X), has_constant="add")
        return float(sm.OLS(rf, design).fit().rsquared)

    base = r2([rz]) if not _is_constant(z) else 0.0
    return float(max(0.0, r2([rz, rs]) - base)) if not _is_constant(z) else float(max(0.0, r2([rs])))


# ------------------------------------------------------------ 3. decision / selection
def concordance_ratio(scores, faults) -> float:
    """
    P(fault(A) > fault(B)) + 0.5 * P(fault(A) = fault(B)), over ordered suite pairs with
    score(A) > score(B). Ties in fault detection count half, so an uninformative metric
    gets 0.5 even when fault scores are heavily tied; 1.0 means a higher score always means
    strictly more fault detection. Returns 0.5 if the metric never separates two suites.
    Equals (1 + Somers' D(faults | scores)) / 2, computed with scipy.stats.somersd.
    """
    s, f = _as_arrays(scores, faults)
    if _is_constant(s) or _is_constant(f):
        return 0.5
    return float((1.0 + stats.somersd(s, f).statistic) / 2.0)


def a12_median_split(scores, faults) -> float:
    """
    Vargha-Delaney A12 between the fault scores of the upper half and the lower half of
    suites ordered by metric score (median split). 0.5 = no effect, 1.0 = upper half always better.
    """
    s, f = _as_arrays(scores, faults)
    med = np.median(s)
    hi, lo = f[s >= med], f[s < med]
    if len(hi) == 0 or len(lo) == 0:
        return 0.5
    return _a12(hi, lo)


def auc_roc(scores, faults) -> float:
    """
    AUC of using the metric score to recognise the *better* suites, where "better" means
    fault score above the median (falls back to >= median when that leaves one class).
    0.5 = random, 1.0 = perfect. Ties in score count half (rank-based, Mann-Whitney).
    """
    s, f = _as_arrays(scores, faults)
    med = np.median(f)
    pos = f > med
    if pos.all() or not pos.any():
        pos = f >= med
    n_pos, n_neg = int(pos.sum()), int((~pos).sum())
    if n_pos == 0 or n_neg == 0 or _is_constant(s):
        return 0.5
    return _a12(s[pos], s[~pos])


def top_k_precision(scores, faults, k_ratio: float = 0.10) -> float:
    """
    Of the suites the metric ranks in its top ``k_ratio``, which fraction are also among the
    top ``k_ratio`` by fault detection. Ties are handled in expectation (tied suites at the
    cut-off share the remaining slots) so the result does not depend on array order.
    """
    s, f = _as_arrays(scores, faults)
    n = len(s)
    if n == 0:
        return 0.0
    k = max(1, int(n * k_ratio))
    f_cut = np.sort(f)[::-1][k - 1]
    good = (f >= f_cut - _EPS).astype(float)  # in the fault top-k (ties included)
    s_cut = np.sort(s)[::-1][k - 1]
    strict = s > s_cut + _EPS
    tied = np.abs(s - s_cut) <= _EPS
    slots = k - int(strict.sum())
    hits = good[strict].sum() + slots * (good[tied].mean() if tied.any() else 0.0)
    # chance level when good has more than k members is higher than k/n; keep raw hit rate
    return float(min(1.0, hits / k))


def selection_regret(scores, faults) -> float:
    """
    max(fault) - expected fault of the suite the metric would pick (argmax of score,
    averaged over ties). Lower is better; 0 means the metric always picks the best suite.
    """
    s, f = _as_arrays(scores, faults)
    if len(s) == 0:
        return 0.0
    picked = np.abs(s - s.max()) <= _EPS
    return float(max(0.0, f.max() - f[picked].mean()))


# -------------------------------------------------- 4. "false comfort" diagnostics
def false_security_rate(scores, faults, threshold: float = 0.8) -> float:
    """Among suites scoring >= threshold, fraction that detect no fault. Lower is better.
    Note: a metric whose scores never reach the threshold gets 0.0 for free."""
    s, f = _as_arrays(scores, faults)
    high = s >= threshold
    return float(np.mean(f[high] <= _EPS)) if high.any() else 0.0


def saturation_rate(scores, faults, threshold: float = 0.99) -> float:
    """Among suites scoring >= threshold (saturated), fraction with fault score < 0.99.
    Lower is better. Same caveat as :func:`false_security_rate`."""
    s, f = _as_arrays(scores, faults)
    sat = s >= threshold
    return float(np.mean(f[sat] < 0.99)) if sat.any() else 0.0


def false_alarm_rate(scores, faults) -> float:
    """Among suites scoring below the median, fraction that reach the maximum fault score.
    Lower is better."""
    s, f = _as_arrays(scores, faults)
    if len(s) == 0 or f.max() <= _EPS:
        return 0.0
    low = s < np.median(s)
    if not low.any():
        return 0.0
    return float(np.mean(np.isclose(f[low], f.max(), atol=1e-5)))


def coefficient_of_variation(scores) -> float:
    """
    CV = sigma/mu of the metric scores, with the *sample* standard deviation (ddof=1), which
    is what reproduces Table 5 of Ba, Jiang & Rigger, "Metamorphic Coverage" (they use it as
    a sensitivity measure). Pure dispersion: ignores faults entirely. 0.0 if n < 2 or mu ~ 0.
    """
    (s,) = _as_arrays(scores)
    if len(s) < 2 or abs(float(np.mean(s))) <= _EPS:
        return 0.0
    return float(stats.variation(s, ddof=1))


# ------------------------------------------- 3b. binary-outcome view (fault found / not found)
def _detected_label(faults: np.ndarray) -> np.ndarray:
    """Boolean 'suite detected a fault' (fault > 0). As in Just et al. (FSE 2014), there is no
    fallback: when every suite has the same outcome the label is constant and callers return
    their neutral value (Just et al. exclude such faults). Note: on an aggregate fault score
    this means 'detected at least one fault'; Just et al. compute it per individual fault."""
    return faults > _EPS


def point_biserial(scores, faults) -> float:
    """
    Point-biserial correlation between the score and the binary outcome "suite detected a fault"
    (Pearson on a 0/1 variable). Used by Just et al. (FSE 2014) because real-fault detection is
    dichotomous. Bounded well below 1 (about 0.8 even for a balanced outcome, lower as it
    becomes imbalanced; Chen et al. 2020, Sec. 5.2). 0.0 if every suite has the same outcome.
    """
    s, f = _as_arrays(scores, faults)
    lab = _detected_label(f)
    if _is_constant(s) or lab.all() or not lab.any():
        return 0.0
    return _nan0(stats.pointbiserialr(lab, s).statistic)


def rank_biserial(scores, faults) -> float:
    """
    Rank-biserial correlation, 2*AUC - 1, between the score and "suite detected a fault"
    (Mann-Whitney based, so robust to non-normal scores). In [-1, 1]; 0 = no relation.
    """
    s, f = _as_arrays(scores, faults)
    lab = _detected_label(f)
    n_pos, n_neg = int(lab.sum()), int((~lab).sum())
    if n_pos == 0 or n_neg == 0 or _is_constant(s):
        return 0.0
    return float(2.0 * _a12(s[lab], s[~lab]) - 1.0)


def logistic_gain(scores, faults, sizes) -> float:
    """
    McFadden pseudo-R2 gain from adding the (standardised) score to a logistic model of
    "suite detected a fault" that already contains suite size. This is the logistic-regression
    analogue of :func:`incremental_r2` for binary outcomes. 0 = adds nothing.
    """
    import warnings
    import statsmodels.api as sm

    s, f, z = _as_arrays(scores, faults, sizes)
    y = _detected_label(f).astype(float)
    if _is_constant(s) or y.min() == y.max():
        return 0.0

    def llf(cols) -> float:
        """Log-likelihood of a statsmodels Logit fit; 0.0 (perfect fit) under complete separation."""
        X = sm.add_constant(np.column_stack(cols), has_constant="add") if cols else np.ones((len(y), 1))
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                return float(sm.Logit(y, X).fit(disp=0, maxiter=200).llf)
        except Exception:  # PerfectSeparationError / singular matrix
            return 0.0

    size_cols = [] if _is_constant(z) else [z]
    null, base, full = llf([]), llf(size_cols), llf(size_cols + [s])
    if -null <= _EPS:
        return 0.0
    # McFadden pseudo-R2 gain: (LL_full - LL_base) / -LL_null
    return float(max(0.0, (full - base) / -null))


# ---------------------------------------------------- 3c. data-quality / bounds diagnostics
def max_attainable_tau(faults) -> float:
    """
    Largest Kendall tau-b ANY untied score vector could reach against these fault values:
    sqrt((n0 - n2) / n0) with n0 = n(n-1)/2 pairs and n2 = pairs tied in ``faults``.
    When fault scores take few distinct values, every correlation is capped below 1 (Chen et al.
    2020, "bounded correlation"), so compare metrics within a subject and read tau relative to this cap.
    """
    (f,) = _as_arrays(faults)
    n = len(f)
    if n < 2:
        return 0.0
    f = np.round(f, 12)
    if _is_constant(f):
        return 0.0
    # tau-b of the best possible untied score: one that orders suites exactly as f does
    return float(stats.kendalltau(stats.rankdata(f, method="ordinal"), f).statistic)


def fault_resolution(faults) -> Dict[str, float]:
    """Summary of how informative the fault vector is: distinct values and the tau cap."""
    (f,) = _as_arrays(faults)
    return {"n_suites": float(len(f)),
            "distinct_values": float(len(np.unique(np.round(f, 12)))),
            "max_attainable_tau": max_attainable_tau(f)}


# ---------------------------------------------- 3d. metamorphic-testing style measures
def fix_location_overlap(covered_by_bug, fix_lines_by_bug) -> float:
    """
    Fraction of bugs whose fix location is touched by the metric's measured code - the main
    validity check of *Metamorphic Coverage* (Ba, Jiang & Rigger; 50 of 64 bugs).
    Both arguments map bug id -> collection of code locations (e.g. ``"file.c:123"``).
    Bugs without a recorded fix location are ignored.
    """
    ids = [b for b, lines in fix_lines_by_bug.items() if len(lines) > 0]
    if not ids:
        return 0.0
    hit = sum(1 for b in ids if set(covered_by_bug.get(b, ())) & set(fix_lines_by_bug[b]))
    return float(hit / len(ids))


def normalized_effectiveness(killed, covered) -> float:
    """
    Inozemtseva & Holmes (ICSE 2014) normalised effectiveness: mutants killed divided by mutants
    the suite *covers* (depth rather than breadth). 0 if nothing is covered.
    """
    covered = float(covered)
    return float(killed) / covered if covered > 0 else 0.0


# ------------------------------------------- 5. comparing two metrics / many hypotheses
def paired_delta_tau(
    scores, baseline_scores, faults, n_boot: int = 500, seed: int = 2026
) -> Tuple[float, Tuple[float, float], float]:
    """
    Delta-tau = tau(scores, faults) - tau(baseline_scores, faults), with a paired bootstrap
    95% percentile CI and a two-sided bootstrap p-value (suites are resampled jointly, so the
    pairing between the two metrics is preserved).
    """
    s, b, f = _as_arrays(scores, baseline_scores, faults)

    def delta_tau(s_, b_, f_, axis=-1):
        return kendall_tau(s_, f_)[0] - kendall_tau(b_, f_)[0]

    delta = delta_tau(s, b, f)
    res = stats.bootstrap((s, b, f), delta_tau, paired=True, vectorized=False,
                          n_resamples=n_boot, confidence_level=0.95, method="percentile",
                          random_state=np.random.default_rng(seed))
    deltas = res.bootstrap_distribution
    ci = (float(res.confidence_interval.low), float(res.confidence_interval.high))
    p = float(min(1.0, 2.0 * min(np.mean(deltas <= 0), np.mean(deltas >= 0))))
    return float(delta), ci, p


def holm_adjusted_pvalues(p_values) -> List[float]:
    """Holm-Bonferroni *adjusted* p-values (step-down, monotone). Same order as input.
    (``bootstrap.holm_bonferroni_correction`` is built on this and returns reject flags.)"""
    from statsmodels.stats.multitest import multipletests

    p = np.asarray(p_values, dtype=float)
    adjusted = np.full(p.shape, np.nan)  # NaN p-values stay NaN and do not count as tests
    ok = np.isfinite(p)
    if ok.any():
        adjusted[ok] = multipletests(p[ok], method="holm")[1]
    return [float(v) for v in adjusted]


# ------------------------------------------------------------------------- registry
@dataclass(frozen=True)
class MetaMetric:
    name: str
    group: str
    func: Callable  # (scores, faults, sizes_or_None) -> float
    higher_is_better: bool
    needs_sizes: bool = False
    uses_faults: bool = True
    description: str = ""


def _need_sizes(sizes):
    if sizes is None:
        raise ValueError("this meta-metric needs `sizes`")
    return sizes


META_METRICS: Dict[str, MetaMetric] = {
    m.name: m
    for m in [
        MetaMetric("kendall_tau", "association", lambda s, f, z: kendall_tau(s, f)[0], True,
                   description="Kendall tau-b between score and fault detection"),
        MetaMetric("spearman_rho", "association", lambda s, f, z: spearman_rho(s, f)[0], True,
                   description="Spearman rank correlation"),
        MetaMetric("pearson_r", "association", lambda s, f, z: pearson_r(s, f)[0], True,
                   description="Pearson linear correlation"),
        MetaMetric("distance_corr", "association", lambda s, f, z: distance_correlation(s, f), True,
                   description="Distance correlation (non-linear dependence)"),
        MetaMetric("mutual_info", "association", lambda s, f, z: mutual_information(s, f), True,
                   description="Mutual information in bits (histogram estimate)"),
        MetaMetric("partial_spearman", "size_control",
                   lambda s, f, z: partial_spearman(s, f, _need_sizes(z)), True, needs_sizes=True,
                   description="Spearman controlling for suite size"),
        MetaMetric("partial_kendall", "size_control",
                   lambda s, f, z: partial_kendall(s, f, _need_sizes(z)), True, needs_sizes=True,
                   description="Kendall partial correlation controlling for suite size"),
        MetaMetric("fixed_size_kendall", "size_control",
                   lambda s, f, z: fixed_size_kendall(s, f, _need_sizes(z)), True, needs_sizes=True,
                   description="Kendall tau inside equal-size groups, averaged"),
        MetaMetric("incremental_r2", "size_control",
                   lambda s, f, z: incremental_r2(s, f, _need_sizes(z)), True, needs_sizes=True,
                   description="Extra R2 of the metric over suite size alone (regression view)"),
        MetaMetric("logistic_gain", "size_control",
                   lambda s, f, z: logistic_gain(s, f, _need_sizes(z)), True, needs_sizes=True,
                   description="McFadden R2 gain of the score over size, for 'detected a fault'"),
        MetaMetric("point_biserial", "binary_outcome", lambda s, f, z: point_biserial(s, f), True,
                   description="Pearson between score and 'detected a fault' (Just et al. 2014)"),
        MetaMetric("rank_biserial", "binary_outcome", lambda s, f, z: rank_biserial(s, f), True,
                   description="2*AUC-1 between score and 'detected a fault' (Just et al. 2014)"),
        MetaMetric("concordance_ratio", "decision", lambda s, f, z: concordance_ratio(s, f), True,
                   description="P(better score -> not worse faults)"),
        MetaMetric("a12_median_split", "decision", lambda s, f, z: a12_median_split(s, f), True,
                   description="Vargha-Delaney A12, upper vs lower half by score"),
        MetaMetric("auc_roc", "decision", lambda s, f, z: auc_roc(s, f), True,
                   description="AUC of score for spotting above-median-fault suites"),
        MetaMetric("top10_precision", "decision", lambda s, f, z: top_k_precision(s, f, 0.10), True,
                   description="Overlap of metric top-10% and fault top-10%"),
        MetaMetric("selection_regret", "decision", lambda s, f, z: selection_regret(s, f), False,
                   description="Fault lost by picking the max-score suite"),
        MetaMetric("false_security_rate", "diagnostic", lambda s, f, z: false_security_rate(s, f), False,
                   description="Suites scoring >=0.8 that catch nothing"),
        MetaMetric("saturation_rate", "diagnostic", lambda s, f, z: saturation_rate(s, f), False,
                   description="Suites scoring >=0.99 that still miss faults"),
        MetaMetric("false_alarm_rate", "diagnostic", lambda s, f, z: false_alarm_rate(s, f), False,
                   description="Below-median-score suites that reach max faults"),
        MetaMetric("coeff_of_variation", "dispersion", lambda s, f, z: coefficient_of_variation(s), True,
                   uses_faults=False, description="sigma/mu of the scores (ignores faults)"),
    ]
}


def evaluate_all(
    scores,
    faults,
    sizes: Optional[np.ndarray] = None,
    names: Optional[List[str]] = None,
) -> Dict[str, float]:
    """
    Compute every registered meta-metric (or only ``names``) for one adequacy metric.
    Meta-metrics that need ``sizes`` are skipped when ``sizes`` is None.
    """
    s, f = _as_arrays(scores, faults)
    z = None if sizes is None else _as_arrays(sizes)[0]
    out: Dict[str, float] = {}
    for name, mm in META_METRICS.items():
        if names is not None and name not in names:
            continue
        if mm.needs_sizes and z is None:
            continue
        out[name] = float(mm.func(s, f, z))
    return out
