"""Step 1: build the shared suites (one JSONL per subject) that every Team 2 member scores.

For each subject, seed, k and m (number of MRs, 1..Ms):
  * the MR combinations of size m are enumerated (Ms <= 6, so at most 20) and used in turn,
    so every combination gets about N / C(Ms, m) suites;
  * a suite takes floor(k/m) valid pairs from each of its MRs, and the k mod m extra pairs go to
    MRs chosen at random; pairs are drawn without replacement.
Only valid pairs (clean.json status 'pass') are used. Output rows:
  {"subject", "seed", "k", "m", "suite_id", "mrs": [...], "idx": [...]}

  python make_suites.py                 # all subjects
  python make_suites.py --smoke         # 1 seed, k=25, 5 suites per m (for timing)
"""

from __future__ import annotations

import argparse
import itertools
import json

import numpy as np

import common as C


def build(name: str, seeds, ks, n_suites: int):
    by_mr = C.valid_pairs_by_mr(name)
    mrs = sorted(by_mr)
    rows = []
    for seed in seeds:
        for k in ks:
            for m in range(1, len(mrs) + 1):
                combos = list(itertools.combinations(mrs, m))
                rng = C.rng_for(seed, k, m, name)
                order = rng.permutation(len(combos))
                for s in range(n_suites):
                    combo = combos[order[s % len(combos)]]
                    base, extra = divmod(k, m)
                    take = {mr: base for mr in combo}
                    for mr in rng.choice(combo, size=extra, replace=False):
                        take[mr] += 1
                    idx = []
                    for mr in combo:
                        pool = by_mr[mr]
                        if take[mr] > len(pool):
                            raise ValueError(f"{name}: MR {mr} has {len(pool)} valid pairs, needs {take[mr]}")
                        idx.extend(rng.choice(pool, size=take[mr], replace=False).tolist())
                    rows.append({"subject": name, "seed": seed, "k": k, "m": m, "suite_id": s,
                                 "mrs": list(combo), "idx": sorted(int(i) for i in idx)})
    return rows, {mr: int(len(v)) for mr, v in by_mr.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subjects", nargs="*", default=C.SUBJECTS)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    seeds, ks, n = (C.SEEDS[:1], [25], 5) if a.smoke else (C.SEEDS, C.KS, C.N_SUITES)
    (C.OUT_DIR / "suites").mkdir(parents=True, exist_ok=True)
    summary = {}
    for name in a.subjects:
        rows, valid = build(name, seeds, ks, n)
        with open(C.suites_path(name), "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        summary[name] = {"suites": len(rows), "valid_pairs_per_mr": valid}
        print(f"[suites] {name:14s} {len(rows):6d} suites  valid/MR={valid}", flush=True)
    json.dump({"seeds": seeds, "ks": ks, "n_suites": n, "subjects": summary},
              open(C.OUT_DIR / "suites" / "_summary.json", "w"), indent=2)


if __name__ == "__main__":
    main()
