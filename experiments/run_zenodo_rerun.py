#!/usr/bin/env python3
"""Re-score the 13 standalone subjects from the downloaded Zenodo packages.

Reuses `evaluate_subject_suites` from run_suite_level_meta_evaluation.py unchanged, but

* reads subjects from the download cache (default ~/.cache/mteval/subjects),
* lets you choose how many suites per subject to use (`--n-suites`; the packaged
  suites.jsonl holds 150-250 suites with 3-5 sizes, the original run kept the first 100,
  which are only sizes 25 and 50),
* writes to a file of your choosing, so the committed
  `suite_level_meta_evaluation.json` is never overwritten.

Then feed the output to run_meta_metric_real_data.py with `--input`.

    python experiments/run_zenodo_rerun.py --n-suites 100  --out experiments/outputs/suite_level_zenodo_first100.json
    python experiments/run_zenodo_rerun.py --n-suites 1000 --out experiments/outputs/suite_level_zenodo_all.json
"""
import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

import run_suite_level_meta_evaluation as ev  # noqa: E402


# ---------------------------------------------------------------------------
# Compatibility shims for the packages as published on Zenodo.
# They are applied here (not in mteval/) so the library code is untouched.
#  1. Siemens/grep elements.npz use keys like `tcas_pair_0000_a_line`; the library
#     reader (LazyElementsArray) looks up `0_a_line` and silently returns all-zero
#     coverage, which turns 10 of the 12 adequacy metrics into constant 0.
#  2. For z3 / cvc4 / sqlite, mutants.json has no `kills` field; mutants_all.json has it,
#     but Subject loads mutants.json first, so every mutant looks unkillable.
# ---------------------------------------------------------------------------
import mteval.core.subject as _subj  # noqa: E402


class _KeyAdapter:
    def __init__(self, npz):
        self._npz = npz
        first = next(iter(npz.files))
        self._prefix = first.split("_pair_")[0] if "_pair_" in first else None

    def _map(self, key):
        if self._prefix is None or key in self._npz.files:
            return key
        p, rest = key.split("_", 1)
        return f"{self._prefix}_pair_{int(p):04d}_{rest}"

    def __contains__(self, key):
        return self._map(key) in self._npz.files

    def __getitem__(self, key):
        return self._npz[self._map(key)]


_orig_init = _subj.Subject.__init__


def _patched_init(self, *a, **k):
    _orig_init(self, *a, **k)
    el = self.telemetry.get("elements")
    if hasattr(el, "_npz") and not isinstance(el._npz, _KeyAdapter):
        el._npz = _KeyAdapter(el._npz)
    if isinstance(self.mutants, list) and not any(
            isinstance(m, dict) and (m.get("kills") or m.get("killing_tests")) for m in self.mutants):
        alt = Path(self.path) / "mutants_all.json"
        if alt.exists():
            try:
                self.mutants = json.load(open(alt, encoding="utf-8"))
            except Exception:
                pass


_subj.Subject.__init__ = _patched_init


def _work(args):
    base, sid, n = args
    return sid, ev.evaluate_subject_suites(Path(base), sid, n_suites=n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subjects-dir", default=str(Path.home() / ".cache" / "mteval" / "subjects"))
    ap.add_argument("--n-suites", type=int, default=100)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()

    t0 = time.time()
    res = {}
    tasks = [(a.subjects_dir, s, a.n_suites) for s in ev.SUBJECTS]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for sid, r in ex.map(_work, tasks):
            if r:
                res[sid] = r
    out = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source": f"Zenodo packages in {a.subjects_dir}, n_suites={a.n_suites}",
        "total_subjects": len(res),
        "total_test_pairs": sum(r["n_pairs"] for r in res.values()),
        "total_evaluated_suites": sum(r["suite_dist"]["n_suites"] for r in res.values()),
        "subjects": res,
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"done in {time.time() - t0:.0f}s -> {a.out}")


if __name__ == "__main__":
    main()
