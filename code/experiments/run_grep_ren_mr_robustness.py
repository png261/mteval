"""Does adding newer MRs change MTEval's conclusions on grep? Supplementary MR set: Ren et al., IST 2026 (grep_ren, 4 MRs);
baseline set: Xie 2013 + Cao 2013 (grep_xie, 6 MRs). Both pair sets were run on the same 1,586 sampled mutants.

  1. Kills: mutants killed by the old pairs, by the new pairs, and by the new pairs only (per new MR too).
  2. Robustness: random suites are drawn from pool OLD (grep_xie pairs) and pool ALL (grep_xie + grep_ren pairs). For each
     metric, Kendall tau-b between the metric and the suite's mutation score (killed / mutants killable in the pool), per
     suite size, then averaged over sizes. The metric ranking of OLD and ALL is compared with Kendall tau.

Input: the pipeline directories (pairs.json, clean.json, cov.jsonl, sample.json, mutants/), copied from the server.
    python experiments/run_grep_ren_mr_robustness.py --xie <grep_xie dir> --ren <grep_ren dir> [--suites 200]
Output: experiments/outputs/grep_ren/{result.json, report.md}"""

import argparse
import json
import warnings
from pathlib import Path

import numpy as np
from scipy import stats

from mteval.metrics import get_metric, list_metrics

SIZES = (10, 25, 50, 100)


def load(d: Path):
    pairs = json.load(open(d / "pairs.json"))
    clean = json.load(open(d / "clean.json"))
    sample = sorted(json.load(open(d / "sample.json"))["sample"])
    cov = {}
    for line in open(d / "cov.jsonl"):
        r = json.loads(line)
        cov[r["id"]] = r
    valid = [p for p in pairs if clean[p["id"]]["status"] == "pass"]
    arr = {k: np.array([[np.concatenate([f[k] for f in cov[p["id"]][s]]) for s in "ab"] for p in valid], dtype=np.int64)
           for k in ("l", "b", "f")}
    col = {p["id"]: i for i, p in enumerate(valid)}
    kill = np.zeros((len(sample), len(valid)), bool)
    crash = np.zeros_like(kill)
    for mi, k in enumerate(sample):
        rec = json.load(open(d / "mutants" / f"{k}.json"))
        for pid in rec["killed"]:
            if pid in col:
                kill[mi, col[pid]] = True
        for pid in rec["crashed"] + rec["timedout"]:
            if pid in col:
                crash[mi, col[pid]] = True
    return {"pairs": valid, "lines": arr["l"], "branches": arr["b"], "functions": arr["f"], "kill": kill, "crash": crash,
            "sample": sample}


def telemetry(x):  # no kill matrix: metrics that need it return NaN and drop out (the truth must not be an input)
    return {"lines": x["lines"], "branches": x["branches"], "functions": x["functions"],
            "mr_ids": np.array([p["mr"] for p in x["pairs"]]),
            "source_ids": np.array([json.dumps(p["a"]["args"]) for p in x["pairs"]])}


def merge(a, b):
    assert a["sample"] == b["sample"], "different mutant samples"
    assert a["lines"].shape[2] == b["lines"].shape[2], "different coverage structure"
    return {"pairs": a["pairs"] + b["pairs"], "sample": a["sample"],
            **{k: np.concatenate([a[k], b[k]], axis=1 if k in ("kill", "crash") else 0)
               for k in ("lines", "branches", "functions", "kill", "crash")}}


def evaluate(x, names, n_suites, seed):
    rng = np.random.default_rng(seed)
    tele = telemetry(x)
    killable = x["kill"].any(axis=1)
    K = x["kill"][killable]
    out = {}
    for k in SIZES:
        suites = [rng.choice(len(x["pairs"]), size=k, replace=False) for _ in range(n_suites)]
        truth = np.array([K[:, s].any(axis=1).mean() for s in suites])
        for n in names:
            m = get_metric(n)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try:
                    v = np.array([m.compute(np.asarray(s), tele) for s in suites], float)
                except Exception:  # metric needs data this pool does not have
                    continue
            if not np.isfinite(v).all() or np.ptp(v) == 0 or np.ptp(truth) == 0:
                continue
            out.setdefault(n, {})[k] = float(stats.kendalltau(v, truth).statistic)
    return {n: {"by_size": t, "mean": float(np.mean(list(t.values())))} for n, t in out.items() if len(t) == len(SIZES)}, \
        int(killable.sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xie", type=Path, required=True)
    ap.add_argument("--ren", type=Path, required=True)
    ap.add_argument("--suites", type=int, default=200)
    ap.add_argument("--seed", type=int, default=20261130)
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "outputs" / "grep_ren")
    a = ap.parse_args()
    xie, ren = load(a.xie), load(a.ren)
    allp = merge(xie, ren)

    kx, kr = xie["kill"].any(axis=1), ren["kill"].any(axis=1)
    per_mr = {}
    for mr in sorted({p["mr"] for p in ren["pairs"]}):
        cols = [i for i, p in enumerate(ren["pairs"]) if p["mr"] == mr]
        km = ren["kill"][:, cols].any(axis=1)
        per_mr[mr] = {"pairs": len(cols), "killed": int(km.sum()), "killed_not_by_old": int((km & ~kx).sum())}
    kills = {"mutants": len(xie["sample"]), "old_pairs": len(xie["pairs"]), "new_pairs": len(ren["pairs"]),
             "killed_old": int(kx.sum()), "killed_new": int(kr.sum()), "killed_both": int((kx & kr).sum()),
             "killed_new_only": int((kr & ~kx).sum()), "killed_old_only": int((kx & ~kr).sum()), "per_new_mr": per_mr}

    names = list_metrics()
    old, n_old = evaluate(xie, names, a.suites, a.seed)
    new, n_all = evaluate(allp, names, a.suites, a.seed)
    rep, _ = evaluate(xie, names, a.suites, a.seed + 1)  # noise floor: the same pool, other suites
    common = sorted(set(old) & set(new) & set(rep))
    vo, vn, vr = (np.array([d[n]["mean"] for n in common]) for d in (old, new, rep))
    rank_tau = float(stats.kendalltau(vo, vn).statistic)
    noise_tau = float(stats.kendalltau(vo, vr).statistic)
    ro = {n: i + 1 for i, n in enumerate(sorted(common, key=lambda n: -old[n]["mean"]))}
    rn = {n: i + 1 for i, n in enumerate(sorted(common, key=lambda n: -new[n]["mean"]))}
    res = {"kills": kills, "killable_old_pool": n_old, "killable_all_pool": n_all, "sizes": SIZES, "suites": a.suites,
           "seed": a.seed, "metrics": len(common), "ranking_kendall_tau": rank_tau, "noise_floor_kendall_tau": noise_tau,
           "per_metric": {n: {"old": old[n], "all": new[n], "old_repeat": rep[n], "rank_old": ro[n], "rank_all": rn[n]}
                          for n in common}}
    a.out.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(a.out / "result.json", "w"), indent=1)

    md = ["# grep: old MRs vs old + Ren et al. 2026 MRs", "",
          f"Mutants {kills['mutants']}; pairs old {kills['old_pairs']}, new {kills['new_pairs']}.",
          f"Killed by old {kills['killed_old']}, by new {kills['killed_new']}, both {kills['killed_both']}, "
          f"new only {kills['killed_new_only']}, old only {kills['killed_old_only']}.", "",
          "| New MR | pairs | killed | killed, not by old |", "| --- | --- | --- | --- |"]
    md += [f"| {m} | {v['pairs']} | {v['killed']} | {v['killed_not_by_old']} |" for m, v in per_mr.items()]
    md += ["", f"Metric ranking, {len(common)} metrics, {a.suites} suites per size {SIZES}: Kendall tau between the "
           f"OLD and ALL rankings = {rank_tau:.3f}; noise floor (OLD vs OLD with other suites) = {noise_tau:.3f}.", "",
           "| Metric | tau OLD | tau OLD (other suites) | tau ALL | rank OLD | rank ALL |", "| --- | --- | --- | --- | --- | --- |"]
    md += [f"| {n} | {old[n]['mean']:.3f} | {rep[n]['mean']:.3f} | {new[n]['mean']:.3f} | {ro[n]} | {rn[n]} |"
           for n in sorted(common, key=lambda n: ro[n])]
    (a.out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
