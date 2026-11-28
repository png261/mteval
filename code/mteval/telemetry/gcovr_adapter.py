"""
Adapter for the Metamorphic Coverage (MC) artifact pipeline (Ba et al., 2025).

The MC artifact instruments C/C++ systems with gcov, exports the coverage of
each single input with ``gcovr --json``, and computes per-pair symmetric
differences in a gcovr plugin. This module ingests those same per-input gcovr
JSON reports and builds aligned (N, 2, E) telemetry, so MC / C_* / k-MR /
ED_* metrics are all computed by mteval from one source of truth.

Collecting one report per input (C/C++ SUT built with --coverage):
    find build -name '*.gcda' -delete          # reset counters
    ./sut < input_k                            # run ONE input
    gcovr -r src --json -o cov/input_k.json    # export

Then:
    pairs = [{"mr_id": "MR1", "source_id": 0,
              "source": "cov/s0.json", "followup": "cov/s0_mr1.json"}, ...]
    telemetry = build_telemetry(pairs)

A side may list several JSON files (multi-input MRs); their counts are summed,
which unions their coverage, as the paper specifies.
No ordered traces come out of gcov, so ED_edit is unavailable for this source.
"""

from __future__ import annotations

import json
from collections import defaultdict
from typing import Any, Dict, List, Sequence, Tuple, Union

import numpy as np

PathOrPaths = Union[str, Sequence[str]]


def parse_gcovr_json(path: str, exclude_throw: bool = False) -> Dict[str, Dict[Tuple, int]]:
    """One gcovr JSON report -> {'lines': {key: count}, 'branches': ..., 'functions': ...}.

    Exception (throw) branches are kept by default, as in the Metamorphic Coverage artifact
    (it never passes --exclude-throw-branches); set exclude_throw=True to drop them."""
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    out: Dict[str, Dict[Tuple, int]] = {"lines": defaultdict(int), "branches": defaultdict(int), "functions": defaultdict(int)}
    for f in doc.get("files", []):
        fname = f.get("file") or f.get("filename")
        for ln in f.get("lines", []):
            if ln.get("gcovr/noncode"):
                continue
            no = ln["line_number"]
            out["lines"][(fname, no)] += int(ln.get("count", 0))
            for bi, br in enumerate(ln.get("branches", [])):
                if exclude_throw and br.get("throw"):
                    continue
                bkey = (fname, no, br.get("blockno", 0), br.get("branchno", bi))
                out["branches"][bkey] += int(br.get("count", 0))
        for fn in f.get("functions", []):
            name = fn.get("demangled_name") or fn.get("name")
            cnt = fn.get("execution_count", fn.get("count", 0))
            out["functions"][(fname, name, fn.get("lineno", 0))] += int(cnt or 0)
    return out


def _merge(paths: PathOrPaths, cache: Dict[str, Dict], exclude_throw: bool = False) -> Dict[str, Dict[Tuple, int]]:
    paths = [paths] if isinstance(paths, str) else list(paths)
    merged: Dict[str, Dict[Tuple, int]] = {"lines": defaultdict(int), "branches": defaultdict(int), "functions": defaultdict(int)}
    for p in paths:
        if p not in cache:
            cache[p] = parse_gcovr_json(p, exclude_throw)
        for g, d in cache[p].items():
            for k, v in d.items():
                merged[g][k] += v
    return merged


def build_telemetry(pairs: Sequence[Dict[str, Any]], exclude_throw: bool = False) -> Dict[str, Any]:
    """pairs: dicts with 'source', 'followup' (path or list of paths), 'mr_id',
    optional 'source_id' and 'evaluated' (bool, default True)."""
    cache: Dict[str, Dict] = {}
    sides: List[Tuple[Dict, Dict]] = [(_merge(p["source"], cache, exclude_throw),
                                       _merge(p["followup"], cache, exclude_throw))
                                      for p in pairs]
    telemetry: Dict[str, Any] = {}
    for g in ("lines", "branches", "functions"):
        keys = sorted({k for s, f in sides for k in (*s[g].keys(), *f[g].keys())}, key=str)
        idx = {k: i for i, k in enumerate(keys)}
        arr = np.zeros((len(pairs), 2, len(keys)), np.int64)
        for r, (s, f) in enumerate(sides):
            for arm, d in enumerate((s, f)):
                for k, v in d[g].items():
                    arr[r, arm, idx[k]] = v
        telemetry[g] = arr
        telemetry[{"lines": "line_keys", "branches": "branch_keys",
                   "functions": "func_keys"}[g]] = keys
    telemetry["elements"] = telemetry["lines"]
    telemetry["mr_ids"] = np.asarray([p["mr_id"] for p in pairs])
    telemetry["source_ids"] = np.asarray([p.get("source_id", i) for i, p in enumerate(pairs)])
    telemetry["mr_evaluated"] = np.asarray([p.get("evaluated", True) for p in pairs], bool)
    return telemetry
