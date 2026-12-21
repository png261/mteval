"""Does adding CODDTest (Zhang & Rigger, SIGMOD 2025) change MTEval's conclusions on SQLite? Same design as
run_grep_ren_mr_robustness.py. Baseline set OLD: the six released MRs (NoREC, TLP where/groupby/having/distinct/aggregate,
6,000 pairs); supplementary set: CODDTest (1,000 pairs). Both kits were run on the same 2,000 sampled Mull mutants and
share one coverage index space (identical cov_meta.json), so their pairs can be pooled.

  1. Kills: mutants killed by OLD, by CODDTest, by CODDTest only; how many of the CODDTest-only kills sit on code that no
     OLD pair executes (mutant not "covered" in the OLD kit's sample.json).
  2. Robustness: random suites from pool OLD and pool ALL (OLD + CODDTest). Per metric, Kendall tau-b between the metric
     and the suite's mutation score (killed / mutants killable in that pool), per size, averaged over sizes; the OLD and
     ALL metric rankings are compared with Kendall tau against a noise floor (OLD vs OLD with other suites).
Kill cells are counted as in the grep analysis (all valid-pair kill cells, crash/timeout cells included); `--strict`
drops cells where the pair also crashed or timed out.

Input: the two mc-validity kit directories (pairs.json, clean.json, sample.json, elements.npz, elements_meta.json in OLD,
mutants/<k>.json).
    python experiments/run_sqlite_codd_mr_robustness.py --old <released kit> --new <CODDTest kit> [--suites 200] [--jobs 8]
Output: experiments/outputs/sqlite_codd/{robustness.json, robustness.md} (robustness_strict.* with --strict)"""

import argparse
import json
import multiprocessing as mp
import os
import time
import warnings
from pathlib import Path

import numpy as np
from scipy import stats

from mteval.metrics import get_metric, list_metrics
from mteval.telemetry.reader import LazyCoverageArray

SIZES = (10, 25, 50, 100)
KINDS = ("line", "hits", "branch", "func")


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def load(d: Path, strict: bool):
    pairs = json.load(open(d / "pairs.json"))
    clean = json.load(open(d / "clean.json"))
    valid = [p for p in pairs if clean.get(str(p["id"]), {}).get("status") == "pass"]
    col = {int(p["id"]): i for i, p in enumerate(valid)}
    sample = json.load(open(d / "sample.json"))["sample"]
    kill = np.zeros((len(sample), len(valid)), bool)
    for mi, m in enumerate(sample):
        f = d / "mutants" / f"{m['k']}.json"
        if not f.exists():
            continue
        r = json.load(open(f))
        bad = {int(p) for p in r.get("crashed", []) + r.get("timedout", [])} if strict else set()
        for p in r.get("killed", []):
            if int(p) in col and int(p) not in bad:
                kill[mi, col[int(p)]] = True
    z = np.load(d / "elements.npz")
    cov = {}
    for i, p in enumerate(valid):
        for s in "ab":
            for k in KINDS:
                key = f"{p['id']}_{s}_{k}"
                if key in z.files:
                    cov[f"{i}_{s}_{k}"] = z[key]
    return {"pairs": valid, "kill": kill, "cov": cov, "sample": sample}


class Pooled(dict):
    """Per-pair coverage of the pooled pairs under the keys LazyCoverageArray reads ({i}_{a|b}_{line|hits|...})."""


def merge(a, b):
    assert [m["id"] for m in a["sample"]] == [m["id"] for m in b["sample"]], "different mutant samples"
    off = len(a["pairs"])
    cov = dict(a["cov"])
    for key, v in b["cov"].items():
        i, rest = key.split("_", 1)
        cov[f"{int(i) + off}_{rest}"] = v
    return {"pairs": a["pairs"] + b["pairs"], "kill": np.concatenate([a["kill"], b["kill"]], axis=1), "cov": cov,
            "sample": a["sample"]}


def telemetry(x, meta):
    n = len(x["pairs"])
    cov = Pooled(x["cov"])
    return {"elements": LazyCoverageArray(cov, n, meta["n_line"], "line"),
            "lines": LazyCoverageArray(cov, n, meta["n_line"], "line", with_counts=True),
            "branches": LazyCoverageArray(cov, n, meta["n_branch"], "branch"),
            "functions": LazyCoverageArray(cov, n, meta["n_func"], "func"),
            "mr_ids": np.array([p["mr"] for p in x["pairs"]]),
            "source_ids": np.array([p["a"] for p in x["pairs"]])}  # every SQLite pair has its own source query


_W = {}  # worker state, inherited by fork


def _metric_job(name):
    tele, suites, truth = _W["tele"], _W["suites"], _W["truth"]
    m = get_metric(name)
    out = {}
    for k in SIZES:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                v = np.array([m.compute(np.asarray(s), tele) for s in suites[k]], float)
            except Exception:  # metric needs data this pool does not have
                return name, None
        if not np.isfinite(v).all() or np.ptp(v) == 0 or np.ptp(truth[k]) == 0:
            return name, None
        out[k] = float(stats.kendalltau(v, truth[k]).statistic)
    return name, {"by_size": out, "mean": float(np.mean(list(out.values())))}


def evaluate(x, meta, names, n_suites, seed, jobs):
    rng = np.random.default_rng(seed)
    killable = x["kill"].any(axis=1)
    K = x["kill"][killable]
    suites = {k: [rng.choice(len(x["pairs"]), size=k, replace=False) for _ in range(n_suites)] for k in SIZES}
    _W.update(tele=telemetry(x, meta), suites=suites,
              truth={k: np.array([K[:, s].any(axis=1).mean() for s in suites[k]]) for k in SIZES})
    with mp.get_context("fork").Pool(jobs) as pool:
        res = dict(pool.imap_unordered(_metric_job, names))
    return {n: r for n, r in res.items() if r is not None}, int(killable.sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", type=Path, required=True)
    ap.add_argument("--new", type=Path, required=True)
    ap.add_argument("--suites", type=int, default=200)
    ap.add_argument("--seed", type=int, default=20261203)
    ap.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 1))
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "outputs" / "sqlite_codd")
    a = ap.parse_args()
    if (a.old / "cov_meta.json").read_bytes() != (a.new / "cov_meta.json").read_bytes():
        raise SystemExit("cov_meta.json differs: the two kits do not share one coverage index space")
    meta = json.load(open(a.old / "elements_meta.json"))
    log("loading OLD")
    old = load(a.old, a.strict)
    log("loading CODDTest")
    new = load(a.new, a.strict)
    allp = merge(old, new)
    log(f"pairs OLD {len(old['pairs'])}, CODDTest {len(new['pairs'])}")

    ko, kn = old["kill"].any(axis=1), new["kill"].any(axis=1)
    reach_old = np.array([bool(m["covered"]) for m in old["sample"]])
    reach_new = np.array([bool(m["covered"]) for m in new["sample"]])
    kills = {"mutants": len(old["sample"]), "old_pairs": len(old["pairs"]), "new_pairs": len(new["pairs"]),
             "reached_old": int(reach_old.sum()), "reached_new": int(reach_new.sum()),
             "reached_new_only": int((reach_new & ~reach_old).sum()),
             "killed_old": int(ko.sum()), "killed_new": int(kn.sum()), "killed_both": int((ko & kn).sum()),
             "killed_new_only": int((kn & ~ko).sum()), "killed_old_only": int((ko & ~kn).sum()),
             "killed_new_only_unreached_by_old": int((kn & ~ko & ~reach_old).sum())}

    names = list_metrics()
    log(f"OLD, {len(names)} metrics")
    r_old, n_old = evaluate(old, meta, names, a.suites, a.seed, a.jobs)
    log("ALL")
    r_all, n_all = evaluate(allp, meta, names, a.suites, a.seed, a.jobs)
    log("OLD repeat (noise floor)")
    r_rep, _ = evaluate(old, meta, names, a.suites, a.seed + 1, a.jobs)
    common = sorted(set(r_old) & set(r_all) & set(r_rep))
    vo, vn, vr = (np.array([d[n]["mean"] for n in common]) for d in (r_old, r_all, r_rep))
    rank_tau = float(stats.kendalltau(vo, vn).statistic)
    noise_tau = float(stats.kendalltau(vo, vr).statistic)
    ro = {n: i + 1 for i, n in enumerate(sorted(common, key=lambda n: -r_old[n]["mean"]))}
    rn = {n: i + 1 for i, n in enumerate(sorted(common, key=lambda n: -r_all[n]["mean"]))}
    rr = {n: i + 1 for i, n in enumerate(sorted(common, key=lambda n: -r_rep[n]["mean"]))}
    res = {"kills": kills, "strict": a.strict, "killable_old_pool": n_old, "killable_all_pool": n_all, "sizes": SIZES,
           "suites": a.suites, "seed": a.seed, "metrics": len(common), "ranking_kendall_tau": rank_tau,
           "noise_floor_kendall_tau": noise_tau,
           "per_metric": {n: {"old": r_old[n], "all": r_all[n], "old_repeat": r_rep[n], "rank_old": ro[n], "rank_all": rn[n],
                              "rank_old_repeat": rr[n]} for n in common}}
    a.out.mkdir(parents=True, exist_ok=True)
    stem = "robustness_strict" if a.strict else "robustness"
    json.dump(res, open(a.out / f"{stem}.json", "w"), indent=1)

    md = [f"# SQLite: six released MRs vs released + CODDTest{' (strict kills)' if a.strict else ''}", "",
          f"Mutants {kills['mutants']}; reached by OLD {kills['reached_old']}, by CODDTest {kills['reached_new']} "
          f"({kills['reached_new_only']} by CODDTest only); pairs OLD {kills['old_pairs']}, CODDTest {kills['new_pairs']}.",
          f"Killed by OLD {kills['killed_old']}, by CODDTest {kills['killed_new']}, both {kills['killed_both']}, CODDTest only "
          f"{kills['killed_new_only']} (of which on code no OLD pair reaches: {kills['killed_new_only_unreached_by_old']}), "
          f"OLD only {kills['killed_old_only']}.", "",
          f"Metric ranking, {len(common)} metrics, {a.suites} suites per size {SIZES}: Kendall tau between the OLD and ALL "
          f"rankings = {rank_tau:.3f}; noise floor (OLD vs OLD with other suites) = {noise_tau:.3f}.", "",
          "| Metric | tau OLD | tau OLD (other suites) | tau ALL | rank OLD | rank OLD (other suites) | rank ALL |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    md += [f"| {n} | {r_old[n]['mean']:.3f} | {r_rep[n]['mean']:.3f} | {r_all[n]['mean']:.3f} | {ro[n]} | {rr[n]} | {rn[n]} |"
           for n in sorted(common, key=lambda n: ro[n])]
    (a.out / f"{stem}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
