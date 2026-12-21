"""Validity controls for the Defect4MR evaluation: can this dataset support the claim "metric X predicts real-defect detection"?

Runs on the same units as run_defect4mr_evaluation.py (case x MR group) and reports, per metric:

  * Negative control: the truth is shuffled (globally, and inside each size group). A pipeline that works gives tau ~ 0; the
    permutation p-value says whether the observed tau is distinguishable from chance. The inside-group shuffle keeps group and size
    structure, so it tests signal *beyond* "bigger suites score higher".
  * Baselines: suite size alone, random scores.
  * Positive control: score = truth + Gaussian noise. The analysis must recover a high tau at low noise.
  * Power: planted signals of known strength; how often the inside-group test detects them with this many cases.
  * Truth construct: the published truth is the *fraction* of a suite's relations that detect the defect; the alternative is the
    *union* (the suite detects the defect if any of its relations does). Both are reported.

    python experiments/run_dataset_controls.py --tarball defect4mr_scientific.tar.gz
"""

import argparse
import hashlib
import importlib.util
import json
import sys
import tarfile
import tempfile
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mteval.metrics import get_metric  # noqa: E402

_spec = importlib.util.spec_from_file_location("run_defect4mr_evaluation", ROOT / "experiments" / "run_defect4mr_evaluation.py")
ev = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ev)

MIN_STRATUM = 8


def tau_b(x, y) -> float:
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan")
    return float(stats.kendalltau(x, y).statistic)


def within_tau(x, y, strata) -> float:
    """Kendall tau-b inside each stratum (here: the number of relations in the suite), averaged weighted by stratum size.
    Strata where the score or the truth is constant carry no information and are skipped."""
    num = den = 0.0
    for s in np.unique(strata):
        m = strata == s
        if m.sum() < MIN_STRATUM:
            continue
        t = tau_b(x[m], y[m])
        if np.isfinite(t):
            num += m.sum() * t
            den += m.sum()
    return num / den if den else float("nan")


def permute_within(y, strata, rng):
    out = y.copy()
    for s in np.unique(strata):
        idx = np.flatnonzero(strata == s)
        out[idx] = y[rng.permutation(idx)]
    return out


def perm_pvalue(stat, x, y, strata, n_perm, rng, within):
    """Two-sided permutation p-value of stat(x, y_perm); also returns the null mean and sd."""
    obs = stat(x, y)
    null = np.array([stat(x, permute_within(y, strata, rng) if within else rng.permutation(y)) for _ in range(n_perm)])
    null = null[np.isfinite(null)]
    p = (1 + np.sum(np.abs(null) >= abs(obs))) / (1 + len(null)) if np.isfinite(obs) and len(null) else float("nan")
    return obs, float(p), float(null.mean()), float(null.std())


def real_truths(root: Path, mats):
    """case -> {group: (mean truth, union truth)} from each case's per-relation reproduced_by_mr."""
    out = {}
    for case_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        case = case_dir.name.lower()
        if case not in mats:
            continue
        hit = json.loads((case_dir / "realbugs.json").read_text())["reproduced_by_mr"]
        tele, suites = mats[case]
        ids = tele["mr_ids"]
        out[case] = {g: (float(np.mean([hit[ids[i]] > 0 for i in idx])), float(any(hit[ids[i]] > 0 for i in idx)))
                     for g, idx in suites.items() if len(idx)}
    return out


def build_units(root: Path):
    mats, face = ev.load_package(root)
    truths = real_truths(root, mats)
    cases = sorted(c for c in face if c in mats)
    rows = []
    for ci, case in enumerate(cases):
        tele, suites = mats[case]
        for g in ev.GROUPS:
            idx = suites[g]
            if len(idx) == 0:
                continue
            scores = {m: float(get_metric(m).compute(idx, tele)) for m in ev.METRICS}
            mean_t, union_t = truths[case][g]
            rows.append((ci, g, len(idx), mean_t, union_t, scores))
    return cases, rows


def fmt(v, nd=3):
    return "n/a" if v is None or not np.isfinite(v) else f"{v:.{nd}f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tarball", type=Path, required=True, help="defect4mr_scientific.tar.gz (MTEval package layout)")
    ap.add_argument("--perms", type=int, default=2000)
    ap.add_argument("--sims", type=int, default=150, help="simulated datasets per planted effect in the power analysis")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path, default=ROOT / "experiments" / "outputs" / "dataset_controls.md")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)

    md5 = hashlib.md5(a.tarball.read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory() as tmp, tarfile.open(a.tarball) as t:
        t.extractall(tmp, filter="data")
        cases, rows = build_units(Path(tmp) / "mteval_dataset")
    group = np.array([r[1] for r in rows]); size = np.array([r[2] for r in rows], float)
    truth_mean = np.array([r[3] for r in rows]); truth_union = np.array([r[4] for r in rows])
    S = {m: np.array([r[5][m] for r in rows]) for m in ev.METRICS}
    n = len(rows)
    out = ["# Dataset validity controls (Defect4MR evaluation)", "",
           f"Archive md5 {md5}; seed {a.seed}; {len(cases)} cases, {n} suites (case x MR group); {a.perms} permutations; library "
           f"versions: numpy {np.__version__}, scipy {__import__('scipy').__version__}.", "",
           "## 0. What the truth looks like", "",
           "| Group | Relations | Units | Mean truth | Distinct truth values | Union truth (any relation detects) |", "|---|---|---|---|---|---|"]
    for g in ev.GROUPS:
        m = group == g
        if m.any():
            out.append(f"| {g} | {int(size[m][0])} | {int(m.sum())} | {fmt(truth_mean[m].mean())} | {len(np.unique(truth_mean[m]))} | {fmt(truth_union[m].mean())} |")
    out += ["", f"Overall: {len(np.unique(truth_mean))} distinct mean-truth values, {len(np.unique(truth_union))} union-truth values; "
            f"tau-b ceiling with ties: {fmt(ev.max_attainable_tau(truth_mean))} (mean) and {fmt(ev.max_attainable_tau(truth_union))} (union). "
            f"Units with constant truth cannot be ranked: the T1 group (truth = 1 in every case) is {int((group == 'T1').sum())} of {n} units.", ""]

    def table(truth, label):
        lines = [f"### Truth = {label}", "",
                 "| Metric | tau (all) | p, global shuffle | tau (no T1) | within-group tau | p, inside-group shuffle | null sd |", "|---|---|---|---|---|---|---|"]
        res = {}
        noT1 = group != "T1"
        for k in ev.METRICS:
            s = S[k]
            ok = np.isfinite(s)
            if ok.sum() < 20 or np.ptp(s[ok]) == 0:
                lines.append(f"| {k} | n/a (constant or too few) | | | | | |")
                continue
            o_all, p_all, _, _ = perm_pvalue(tau_b, s[ok], truth[ok], size[ok], a.perms, rng, within=False)
            m2 = ok & noT1
            o_no = tau_b(s[m2], truth[m2])
            o_in, p_in, _, sd_in = perm_pvalue(lambda x, y: within_tau(x, y, size[ok]), s[ok], truth[ok], size[ok], a.perms, rng, within=True)
            res[k] = (o_all, p_all, o_in, p_in)
            lines.append(f"| {k} | {fmt(o_all)} | {fmt(p_all, 4)} | {fmt(o_no)} | {fmt(o_in)} | {fmt(p_in, 4)} | {fmt(sd_in)} |")
        return lines, res

    out += ["## 1. Negative control: shuffled truth", "",
            "p-values are two-sided permutation p-values (no multiple-comparison correction; 8 metrics). 'within-group tau' is Kendall tau-b computed "
            "inside each group of equal suite size and averaged weighted by group size, so a metric that only re-expresses size scores about 0.", ""]
    l1, res_mean = table(truth_mean, "fraction of relations that detect the defect (published)")
    l2, res_union = table(truth_union, "union (the suite detects the defect if any relation does)")
    out += l1 + [""] + l2 + [""]

    out += ["## 2. Baselines", "", "| Baseline | tau vs mean truth | tau vs union truth |", "|---|---|---|",
            f"| suite size alone | {fmt(tau_b(size, truth_mean))} | {fmt(tau_b(size, truth_union))} |",
            f"| random score (mean of 200 draws) | {fmt(np.mean([tau_b(rng.random(n), truth_mean) for _ in range(200)]))} | "
            f"{fmt(np.mean([tau_b(rng.random(n), truth_union) for _ in range(200)]))} |", "",
            "A metric is only informative about the defect if it beats 'suite size alone' within groups (section 1), because size is free.", ""]

    out += ["## 3. Positive control: truth plus noise", "",
            "score = truth + N(0, sigma). The pipeline must recover a high tau at small sigma and lose it as sigma grows.", "",
            "| sigma | tau (all) | within-group tau |", "|---|---|---|"]
    for sg in (0.0, 0.1, 0.25, 0.5, 1.0, 2.0):
        z = truth_mean + rng.normal(0, sg, n) if sg else truth_mean.copy()
        out.append(f"| {sg} | {fmt(tau_b(z, truth_mean))} | {fmt(within_tau(z, truth_mean, size))} |")
    out.append("")

    out += ["## 4. Power: planted signal inside size groups", "",
            f"score = d * truth + N(0, 1) added independently to every unit, then the inside-group shuffle test at alpha = 0.05 ({a.sims} simulated "
            "datasets, 300 permutations each). Units are treated as independent, so real power is lower than shown (suites of one case are correlated).", "",
            "| planted d | mean within-group tau | power |", "|---|---|---|"]
    for d in (0.25, 0.5, 1.0, 2.0):
        taus, hits = [], 0
        for _ in range(a.sims):
            z = d * truth_mean + rng.normal(0, 1, n)
            obs, p, _, _ = perm_pvalue(lambda x, y: within_tau(x, y, size), z, truth_mean, size, 300, rng, within=True)
            taus.append(obs); hits += p < 0.05
        out.append(f"| {d} | {fmt(np.nanmean(taus))} | {hits / a.sims:.2f} |")
    out.append("")

    sig_mean = [k for k, v in res_mean.items() if v[3] < 0.05]
    sig_union = [k for k, v in res_union.items() if v[3] < 0.05]
    out += ["## 5. Reading", "",
            f"- Metrics with a within-group signal at p < 0.05 (uncorrected): mean truth: {', '.join(sig_mean) or 'none'}; union truth: {', '.join(sig_union) or 'none'}.",
            "- Compare the 'tau (all)' and 'within-group tau' columns: the drop is the part of the apparent predictive power that is only suite size or group membership.",
            "- If the planted-signal power in section 4 is low for the effect sizes you care about, add cases before polishing anything else."]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
