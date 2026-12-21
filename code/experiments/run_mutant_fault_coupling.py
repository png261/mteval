"""Do the Mull mutants stand in for SIR's hand-seeded faults? (task: mutant bias)

SIR programs ship hand-seeded faulty versions (faults/<version>.json: the valid pairs whose MR is violated on that
version). Following Andrews, Briand & Labiche (ICSE 2005, "Is mutation an appropriate tool for testing
experiments?", also on the Siemens programs), random suites are drawn from the valid pairs and two scores are
compared per suite:
    MS = killed / killable mutants         (mutants killed by at least one valid pair of the pool)
    FD = detected / detectable seeded faults
  1. Difficulty: mean MS vs mean FD per suite size (Andrews et al.: seeded faults were harder to detect than mutants).
  2. Agreement: Kendall tau-b between MS and FD over the suites.
  3. Metric ranking: Kendall tau-b of every adequacy metric with MS and with FD (mean over sizes); the two metric
     rankings are compared with Kendall tau, against noise floors (each ranking against itself from other suites).
  4. Mutant mix: mutants, killable and killed share per Mull operator.

    python experiments/run_mutant_fault_coupling.py --packages <dir with mteval_<subject>_v1/> [--suites 300]
Output: experiments/outputs/mutant_fault_coupling/{result.json, report.md}"""

import argparse
import collections
import glob
import json
import os
import warnings
from pathlib import Path

import numpy as np
from scipy import stats

from mteval.core.subject import Subject
from mteval.metrics import get_metric, list_metrics

SIZES = (10, 25, 50)
SUBJECTS = ("tcas", "totinfo", "replace", "schedule", "schedule2", "printtokens", "printtokens2")
KILL_KEYS = ("kill_matrix", "kill_matrix_strict", "crash_matrix", "mutant_valid", "mutant_ids", "minimal_mask",
             "mutant_reached", "mutant_crash_dominated", "mutant_line")


def load(d: Path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        sub = Subject(str(d))
    t = sub.telemetry
    clean = json.load(open(d / "clean.json"))
    n = np.asarray(t["kill_matrix"]).shape[1]
    valid = np.array([clean.get(str(i), {}).get("status") == "pass" for i in range(n)])
    K = np.asarray(t["kill_matrix"], bool)
    K = K[np.asarray(t["mutant_valid"], bool) & (K & valid).any(axis=1)]
    faults = []
    for f in sorted(glob.glob(str(d / "faults" / "*.json"))):
        r = json.load(open(f))
        if r.get("version") == "orig":  # the original program, kept in faults/ as the reference run: not a fault
            continue
        row = np.zeros(n, bool)
        row[[p for p in r.get("kills", []) if 0 <= p < n]] = True
        faults.append((r.get("version", os.path.basename(f)), row & valid))
    F = np.array([row for _, row in faults if row.any()])
    ops = collections.Counter()
    ops_k = collections.Counter()
    ops_ok = collections.Counter()
    allK = np.asarray(t["kill_matrix"], bool)
    for i, m in enumerate(sub._mutant_records()):
        op = str(m.get("op", "?"))
        ops[op] += 1
        ops_ok[op] += bool(t["mutant_valid"][i])
        ops_k[op] += bool((allK[i] & valid).any())
    tele = {k: v for k, v in t.items() if k not in KILL_KEYS}
    for k in ("elements", "lines", "branches", "functions"):  # lazy per-pair arrays: decode once (SIR pools are small)
        if k in tele and not isinstance(tele[k], np.ndarray):
            tele[k] = np.asarray(tele[k][np.arange(n)])
    return {"pool": np.flatnonzero(valid), "K": K, "F": F, "n_faults": len(faults), "tele": tele,
            "ops": {o: {"mutants": ops[o], "valid": ops_ok[o], "killable": ops_k[o]} for o in ops}}


def suites(pool, n_suites, seed):
    rng = np.random.default_rng(seed)
    return {k: [rng.choice(pool, size=k, replace=False) for _ in range(n_suites)] for k in SIZES}


def tau(x, y):
    return float(stats.kendalltau(x, y).statistic) if np.ptp(x) > 0 and np.ptp(y) > 0 else float("nan")


def metric_taus(x, S, names, truth):
    out = {}
    for n in names:
        m = get_metric(n)
        per = {}
        for k, ss in S.items():
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try:
                    v = np.array([m.compute(np.asarray(s), x["tele"]) for s in ss], float)
                except Exception:
                    break
            if not np.isfinite(v).all():
                break
            per[k] = {t: tau(v, truth[t][k]) for t in truth}
        if len(per) == len(SIZES):
            with warnings.catch_warnings():  # a size where FD is constant gives NaN: average the others
                warnings.simplefilter("ignore", RuntimeWarning)
                out[n] = {t: float(np.nanmean([per[k][t] for k in SIZES])) for t in truth}
    return out


def analyse(x, names, n_suites, seed):
    S, S2 = suites(x["pool"], n_suites, seed), suites(x["pool"], n_suites, seed + 1)
    score = lambda M, ss: np.array([M[:, s].any(axis=1).mean() for s in ss])  # noqa: E731
    truth = {"MS": {k: score(x["K"], S[k]) for k in SIZES}, "FD": {k: score(x["F"], S[k]) for k in SIZES}}
    truth2 = {"MS2": {k: score(x["K"], S2[k]) for k in SIZES}, "FD2": {k: score(x["F"], S2[k]) for k in SIZES}}
    diff = {k: {"MS_mean": float(truth["MS"][k].mean()), "FD_mean": float(truth["FD"][k].mean()),
                "MS_distinct": int(len(np.unique(truth["MS"][k]))), "FD_distinct": int(len(np.unique(truth["FD"][k]))),
                "tau_MS_FD": tau(truth["MS"][k], truth["FD"][k])} for k in SIZES}
    mt = metric_taus(x, S, names, truth)
    mt2 = metric_taus(x, S2, names, truth2)
    common = sorted(n for n in mt if n in mt2 and np.isfinite(mt[n]["MS"]) and np.isfinite(mt[n]["FD"]))
    common = [n for n in common if np.isfinite(mt2[n]["FD2"])]
    vm, vf, vr, vr2 = (np.array([d[n][k] for n in common]) for d, k in ((mt, "MS"), (mt, "FD"), (mt2, "MS2"), (mt2, "FD2")))
    rk = lambda v: {n: i + 1 for i, n in enumerate(sorted(common, key=lambda n: -v[common.index(n)]))}  # noqa: E731
    rm, rf = rk(vm), rk(vf)
    return {"pairs": int(len(x["pool"])), "killable_mutants": int(len(x["K"])), "seeded_faults": x["n_faults"],
            "detectable_faults": int(len(x["F"])), "by_size": diff, "metrics": len(common),
            "ranking_tau_MS_vs_FD": tau(vm, vf), "noise_floor_tau_MS": tau(vm, vr), "noise_floor_tau_FD": tau(vf, vr2),
            "per_metric": {n: {"tau_MS": mt[n]["MS"], "tau_FD": mt[n]["FD"], "tau_MS_other_suites": mt2[n]["MS2"],
                               "rank_MS": rm[n], "rank_FD": rf[n]} for n in common},
            "operators": x["ops"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--packages", type=Path, required=True)
    ap.add_argument("--subjects", nargs="*", default=list(SUBJECTS))
    ap.add_argument("--suites", type=int, default=300)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "outputs" / "mutant_fault_coupling")
    a = ap.parse_args()
    names = list_metrics()
    res = {}
    for s in a.subjects:
        d = a.packages / f"mteval_{s}_v1"
        if not d.is_dir():
            print(f"skip {s}: {d} not found")
            continue
        res[s] = analyse(load(d), names, a.suites, a.seed)
        r = res[s]
        print(f"{s}: faults {r['detectable_faults']}/{r['seeded_faults']}, mutants {r['killable_mutants']}, "
              f"ranking tau MS vs FD {r['ranking_tau_MS_vs_FD']:.3f} (noise floor MS {r['noise_floor_tau_MS']:.3f}, "
              f"FD {r['noise_floor_tau_FD']:.3f})", flush=True)
    a.out.mkdir(parents=True, exist_ok=True)
    json.dump({"sizes": SIZES, "suites": a.suites, "seed": a.seed, "subjects": res}, open(a.out / "result.json", "w"),
              indent=1)

    md = ["# Mutants vs SIR hand-seeded faults", "",
          f"{a.suites} random suites per size {SIZES} from the valid pairs; seed {a.seed}.", "",
          "| Subject | Seeded faults (detectable) | Killable mutants | k | mean MS | mean FD | tau(MS, FD) |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for s, r in res.items():
        for k in SIZES:
            b = r["by_size"][k]
            md.append(f"| {s} | {r['seeded_faults']} ({r['detectable_faults']}) | {r['killable_mutants']} | {k} | "
                      f"{b['MS_mean']:.3f} | {b['FD_mean']:.3f} | {b['tau_MS_FD']:.3f} |")
    md += ["", "| Subject | Metrics | Ranking tau, MS vs FD | Noise floor MS | Noise floor FD |", "| --- | --- | --- | --- | --- |"]
    md += [f"| {s} | {r['metrics']} | {r['ranking_tau_MS_vs_FD']:.3f} | {r['noise_floor_tau_MS']:.3f} | "
           f"{r['noise_floor_tau_FD']:.3f} |" for s, r in res.items()]
    for s, r in res.items():
        md += ["", f"## {s}: metric tau with MS and with FD (mean over sizes)", "",
               "| Metric | tau MS | tau FD | rank MS | rank FD |", "| --- | --- | --- | --- | --- |"]
        md += [f"| {n} | {v['tau_MS']:.3f} | {v['tau_FD']:.3f} | {v['rank_MS']} | {v['rank_FD']} |"
               for n, v in sorted(r["per_metric"].items(), key=lambda kv: kv[1]["rank_MS"])]
        md += ["", "| Mull operator | mutants | valid | killable |", "| --- | --- | --- | --- |"]
        md += [f"| {o} | {v['mutants']} | {v['valid']} | {v['killable']} |"
               for o, v in sorted(r["operators"].items(), key=lambda kv: -kv[1]["mutants"])]
    (a.out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
