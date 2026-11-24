#!/usr/bin/env python3
"""
Synthetic validation of meta-metrics.

Question answered: *given adequacy metrics whose true quality we know in advance, which
meta-metrics rank them correctly and robustly?*

We simulate suites whose real fault detection depends on a hidden quality ``q`` AND on
suite size (the classic confounder), then build adequacy metrics of known quality:

    good      strong dependence on q
    medium    medium dependence on q
    weak      weak dependence on q
    noise     no dependence on anything
    size_only tracks suite size only (looks good in raw correlation, carries NO real signal)
    inverted  anti-correlated with q (a harmful metric)
    saturated 'good' clipped so the top third of suites all score 1.0 (ties)
    tiny_noise pure noise squeezed into [0, 0.1] (scale trap for threshold-based diagnostics)

Every meta-metric in ``mteval.meta_analysis.META_METRICS`` is then applied and graded on:

    core_acc      % of must-win comparisons ranked correctly
                  (good>medium>weak>noise, good>inverted, noise>inverted)
    confound_acc  % of comparisons won where size_only is the loser (weak>size_only, ...)
    scale_acc     good must beat tiny_noise (is the meta-metric fooled by score scale?)
    power         P(good's value exceeds the 95th percentile of noise's values)
    size_fp       P(size_only's value exceeds that same threshold)  -> false positive
    null_mean     mean value on the pure-noise metric (bias; ideally 0 / chance level)
    sat_power     same as power, for the saturated (tie-heavy) metric

Output goes to NEW files (never overwrites paper outputs):
    experiments/outputs/meta_metric_synthetic_validation.json / .md
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mteval.meta_analysis.meta_metrics import META_METRICS, evaluate_all  # noqa: E402

OUT_DIR = ROOT / "experiments" / "outputs"

# (name, weight on q, weight on size, noise sd) before percentile-ranking
METRIC_RECIPES = {
    "good": (1.0, 0.5, 0.3),
    "medium": (0.5, 0.5, 0.8),
    "weak": (0.2, 0.5, 1.0),
    "noise": (0.0, 0.0, 1.0),
    "size_only": (0.0, 1.0, 0.3),
    "inverted": (-1.0, 0.5, 0.3),
}

# (better, worse) - the better metric MUST receive the better meta-metric value
CORE_PAIRS = [("good", "medium"), ("medium", "weak"), ("weak", "noise"), ("good", "noise"),
              ("good", "inverted"), ("noise", "inverted")]
CONFOUND_PAIRS = [("weak", "size_only"), ("medium", "size_only"), ("good", "size_only")]
SCALE_PAIRS = [("good", "tiny_noise"), ("weak", "tiny_noise")]

SCENARIOS = {
    "real_like (n=100, sizes 25/50)": dict(n=100, sizes=[25, 50]),
    "small (n=50, sizes 25/50)": dict(n=50, sizes=[25, 50]),
    "large (n=400, 5 sizes)": dict(n=400, sizes=[10, 20, 30, 40, 50]),
}
N_DEFECTS = 20


def _pct_rank(x: np.ndarray) -> np.ndarray:
    """Percentile rank in (0, 1]: makes every metric live on the same [0,1] scale."""
    return (np.argsort(np.argsort(x)) + 1.0) / len(x)


def make_replicate(rng: np.random.Generator, n: int, sizes):
    size = rng.choice(sizes, size=n).astype(float)
    size_z = (size - size.mean()) / (size.std() + 1e-9)
    q = rng.normal(size=n)
    logit = 1.0 * q + 0.8 * size_z - 0.3
    faults = rng.binomial(N_DEFECTS, 1.0 / (1.0 + np.exp(-logit))) / N_DEFECTS

    scores = {}
    for name, (wq, ws, sd) in METRIC_RECIPES.items():
        scores[name] = _pct_rank(wq * q + ws * size_z + sd * rng.normal(size=n))
    scores["saturated"] = np.clip(1.5 * scores["good"], 0.0, 1.0)
    scores["tiny_noise"] = 0.1 * _pct_rank(rng.normal(size=n))
    return scores, faults, size


def directed(name: str, v: float) -> float:
    """Orient so that bigger always means 'meta-metric judges the metric better'."""
    return v if META_METRICS[name].higher_is_better else -v


def run_scenario(n_rep: int, seed: int, n: int, sizes) -> dict:
    rng = np.random.default_rng(seed)
    meta_names = list(META_METRICS)
    # vals[meta][metric] -> array over replicates (direction-adjusted)
    vals = {m: {} for m in meta_names}
    raw_noise_mean = {m: [] for m in meta_names}
    for _ in range(n_rep):
        scores, faults, size = make_replicate(rng, n, sizes)
        for metric, s in scores.items():
            res = evaluate_all(s, faults, size)
            for m, v in res.items():
                vals[m].setdefault(metric, []).append(directed(m, v))
                if metric == "noise":
                    raw_noise_mean[m].append(v)

    report = {}
    for m in meta_names:
        V = {k: np.array(v) for k, v in vals[m].items()}

        def acc(pairs):
            out = []
            for better, worse in pairs:
                d = V[better] - V[worse]
                out.append(np.mean((d > 1e-12) + 0.5 * (np.abs(d) <= 1e-12)))
            return float(np.mean(out))

        thr = np.percentile(V["noise"], 95)
        report[m] = {
            "core_acc": acc(CORE_PAIRS),
            "confound_acc": acc(CONFOUND_PAIRS),
            "scale_acc": acc(SCALE_PAIRS),
            "power": float(np.mean(V["good"] > thr)),
            "size_fp": float(np.mean(V["size_only"] > thr)),
            "sat_power": float(np.mean(V["saturated"] > thr)),
            "null_mean": float(np.mean(raw_noise_mean[m])),
        }
    return report


def verdict(r: dict) -> str:
    flags = []
    if r["core_acc"] < 0.90:
        flags.append("weak ranking")
    if r["power"] < 0.80:
        flags.append("low power")
    if r["size_fp"] > 0.10:
        flags.append("fooled by size")
    if r["scale_acc"] < 0.90:
        flags.append("scale-dependent")
    return "OK" if not flags else "; ".join(flags)


def to_markdown(results: dict, n_rep: int) -> str:
    L = ["# Meta-metric synthetic validation", "",
         f"Replicates per scenario: {n_rep}. Generated by "
         "`experiments/run_meta_metric_synthetic_validation.py`.", "",
         "Columns: **core_acc** = core must-win pairs ranked correctly; **confound_acc** = wins "
         "against the size-only metric; **scale_acc** = not fooled by score scale; **power** = "
         "good metric detected at 5% false-positive level; **size_fp** = size-only metric "
         "wrongly declared good at that level (want ~0.05); **null_mean** = value on a pure-noise "
         "metric (want 0 for correlations, 0.5 for A12/AUC/concordance).", ""]
    for scen, rep in results.items():
        L += [f"## {scen}", "",
              "| meta-metric | group | core_acc | confound_acc | scale_acc | power | sat_power | size_fp | null_mean | verdict |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        for m, r in sorted(rep.items(), key=lambda kv: -(kv[1]["core_acc"] + kv[1]["confound_acc"] + kv[1]["power"])):
            L.append(f"| {m} | {META_METRICS[m].group} | {r['core_acc']:.2f} | {r['confound_acc']:.2f} | "
                     f"{r['scale_acc']:.2f} | {r['power']:.2f} | {r['sat_power']:.2f} | {r['size_fp']:.2f} | "
                     f"{r['null_mean']:+.3f} | {verdict(r)} |")
        L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--replicates", type=int, default=200)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out-prefix", default="meta_metric_synthetic_validation")
    args = ap.parse_args()

    t0 = time.time()
    results = {}
    for i, (name, cfg) in enumerate(SCENARIOS.items()):
        print(f"[*] scenario {name} ...", flush=True)
        results[name] = run_scenario(args.replicates, args.seed + i, **cfg)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / f"{args.out_prefix}.json").write_text(json.dumps(
        {"replicates": args.replicates, "seed": args.seed, "scenarios": results}, indent=2), encoding="utf-8")
    md = to_markdown(results, args.replicates)
    (OUT_DIR / f"{args.out_prefix}.md").write_text(md, encoding="utf-8")
    print(md)
    print(f"\n[done] {time.time() - t0:.1f}s -> {OUT_DIR / args.out_prefix}.(json|md)")


if __name__ == "__main__":
    main()
