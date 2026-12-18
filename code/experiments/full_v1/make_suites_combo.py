"""Combo run, step 1: suites for Figure 2 by MR combination (outline V-B).

The main run rotates the MR combinations inside N = 100 suites per (seed, k, m), so on 6-MR subjects a
combination gets only ~5 suites per seed. Here every combination of m < Ms MRs gets its own
N_COMBO suites per seed at k = MAIN_K (m = Ms has one combination: reused from the main run).
Same sampling rule as make_suites.py: floor(k/m) valid pairs per MR, k mod m extra pairs to random MRs.

Output (MTEVAL_OUT_DIR, default results_combo/): suites/<subject>.jsonl with the same columns as the
main run, so score_metrics.py scores it unchanged.

  python make_suites_combo.py                  # N_COMBO = 25 per combination per seed
  python make_suites_combo.py --smoke          # 1 seed, 2 suites per combination (timing)
"""

from __future__ import annotations

import argparse
import itertools
import json

import common as C

N_COMBO = 25


def build(name: str, seeds, k: int, n_combo: int):
    by_mr = C.valid_pairs_by_mr(name)
    mrs = sorted(by_mr)
    rows = []
    for seed in seeds:
        for m in range(1, len(mrs)):                       # m = Ms is taken from the main run
            sid = 0
            for combo in itertools.combinations(mrs, m):
                rng = C.rng_for(seed, k, m, name, "combo", "+".join(combo))
                base, extra = divmod(k, m)
                for _ in range(n_combo):
                    take = {mr: base for mr in combo}
                    for mr in rng.choice(combo, size=extra, replace=False):
                        take[mr] += 1
                    idx = []
                    for mr in combo:
                        pool = by_mr[mr]
                        if take[mr] > len(pool):
                            raise ValueError(f"{name}: MR {mr} has {len(pool)} valid pairs, needs {take[mr]}")
                        idx.extend(rng.choice(pool, size=take[mr], replace=False).tolist())
                    rows.append({"subject": name, "seed": seed, "k": k, "m": m, "suite_id": sid,
                                 "mrs": list(combo), "idx": sorted(int(i) for i in idx)})
                    sid += 1
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subjects", nargs="*", default=C.SUBJECTS)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--n-combo", type=int, default=N_COMBO)
    a = ap.parse_args()
    seeds, n = (C.SEEDS[:1], 2) if a.smoke else (C.SEEDS, a.n_combo)
    (C.OUT_DIR / "suites").mkdir(parents=True, exist_ok=True)
    summary = {}
    for name in a.subjects:
        rows = build(name, seeds, C.MAIN_K, n)
        with open(C.suites_path(name), "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        summary[name] = len(rows)
        print(f"[combo-suites] {name:14s} {len(rows):6d} suites", flush=True)
    json.dump({"seeds": seeds, "k": C.MAIN_K, "n_per_combo": n, "suites": summary},
              open(C.OUT_DIR / "suites" / "_summary.json", "w"), indent=2)


if __name__ == "__main__":
    main()
