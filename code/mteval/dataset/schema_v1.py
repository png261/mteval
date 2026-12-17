"""
Strict checks of the published package schema `mteval-package/1` (docs/PACKAGE_SCHEMA_v1.md).

`mteval dataset validate` runs these on every package whose `subject_meta.json` declares
`schema_version: "mteval-package/1"`. They are the invariants the build server checked with
`factory/release_v1/release/check_package.py`, moved into the reader so that users and CI can run them:

  * required files and metadata fields, `counts` consistent with the data;
  * pair ids 0..n-1, one Input encoding (`argv`, `stdin`, `file`), MR ids that match `mr_spec.json`;
  * `clean.json` covers every pair with a known status;
  * every kill, crash and timeout (mutants and seeded faults) lies on a valid pair; the control build kills nothing;
  * `population.json` agrees with `counts` and the mutant records;
  * coverage arrays (line, branch, function) present for every valid pair, integer and inside the element universe;
  * optionally, one row of `expected_metrics.json` per (MR, suite) with valid pairs, each recomputed from the package.

The JSON Schemas in docs/schema/v1 define each file on its own; the type rules they share with these checks (Input
encoding, statuses, required numeric fields) are repeated here so that validation needs no extra dependency.

Each check returns plain error strings; an empty list means the package conforms.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Set

import numpy as np

SCHEMA_ID = "mteval-package/1"

REQUIRED_FILES = [
    "README.md", "subject_meta.json", "mr_spec.json", "pairs.json", "clean.json", "elements.npz",
    "elements_meta.json", "mutants_all.json", "population.json", "expected_metrics.json", "MANIFEST.sha256",
]
REQUIRED_META = ["schema_version", "package_version", "subject", "tier", "mrs", "counts", "ground_truth", "toolchain"]
REQUIRED_COUNTS = ["pairs", "valid_pairs", "invalid_pairs", "mutants_population", "mutants_run"]
TIERS = {"small", "medium", "large"}
# nondet_or_status is what the factory pipelines write (z3 v1.0 has 154); nondet is the name in earlier drafts
CLEAN_STATUSES = {"pass", "fail", "nondet", "nondet_or_status", "cov_empty", "cov_corrupt", "error"}
SUITES = range(1, 11)     # original suites; suite 0 = pairs outside the 10 suites, no reference row
INPUT_KEYS = {"argv", "stdin", "file"}
OUTCOME_KEYS = ("kills", "crashes", "timedout")
# One outcome per (mutant, valid pair) cell (DATASET_TODO_v2 item 1); "pass" cells are not listed in cell_status.
CELL_STATUSES = ("pass", "violated", "crash", "timeout", "output_cap")
ROW_FIELDS = ("valid_pairs", "line", "branch", "func", "mc_line", "killed", "crashed", "ms")
COV_KINDS = ("line", "branch", "func")
TOLERANCE = 1e-9          # expected_metrics.json is written by the packer from the same data
MAX_LISTED = 5            # offending ids quoted per error message


def is_schema_v1(meta: Any) -> bool:
    return isinstance(meta, dict) and meta.get("schema_version") == SCHEMA_ID


def _ids(xs) -> str:
    xs = sorted(xs, key=str)
    more = f" (+{len(xs) - MAX_LISTED} more)" if len(xs) > MAX_LISTED else ""
    return ", ".join(map(str, xs[:MAX_LISTED])) + more


def _load(root: Path, name: str, errors: List[str]) -> Any:
    try:
        with open(root / name, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        errors.append(f"{name}: unreadable ({type(e).__name__}: {e})")
        return None


def _check_meta(meta: Dict[str, Any], errors: List[str]) -> None:
    missing = [k for k in REQUIRED_META if k not in meta]
    if missing:
        errors.append(f"subject_meta.json: missing fields {missing}")
    for k in ("package_version", "subject"):
        if k in meta and not isinstance(meta[k], str):
            errors.append(f"subject_meta.json: {k} must be a string")
    if "mrs" in meta and not (isinstance(meta["mrs"], list) and all(isinstance(m, str) for m in meta["mrs"])):
        errors.append("subject_meta.json: mrs must be a list of strings")
    if "tier" in meta and meta["tier"] not in TIERS:
        errors.append(f"subject_meta.json: tier {meta['tier']!r} is not one of {sorted(TIERS)}")
    counts = meta.get("counts")
    if isinstance(counts, dict):
        miss = [k for k in REQUIRED_COUNTS if k not in counts]
        if miss:
            errors.append(f"subject_meta.json: counts misses {miss}")
        bad = [k for k in REQUIRED_COUNTS if k in counts and not _is_int(counts[k])]
        if bad:
            errors.append(f"subject_meta.json: counts {bad} must be non-negative integers")
    elif "counts" in meta:
        errors.append("subject_meta.json: counts must be an object")


def _is_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool) and x >= 0


def _is_input(x: Any) -> bool:
    return (isinstance(x, dict) and set(x) == INPUT_KEYS and isinstance(x["argv"], list)
            and all(isinstance(a, str) for a in x["argv"])
            and all(x[k] is None or isinstance(x[k], str) for k in ("stdin", "file")))


def _check_pairs(pairs: Any, mr_spec: Any, meta: Dict[str, Any], errors: List[str]) -> List[Dict[str, Any]]:
    if not isinstance(pairs, list) or not pairs:
        errors.append("pairs.json: must be a non-empty list")
        return []
    not_obj = [i for i, p in enumerate(pairs) if not isinstance(p, dict)]
    if not_obj:
        errors.append(f"pairs.json: {len(not_obj)} entries are not objects (positions {_ids(not_obj)})")
        return []
    if [p.get("id") for p in pairs] != list(range(len(pairs))):
        errors.append("pairs.json: ids must be 0..n-1 in order")
    bad_enc = [p.get("id") for p in pairs if not all(_is_input(p.get(s)) for s in "ab")]
    if bad_enc:
        errors.append(f"pairs.json: {len(bad_enc)} pairs do not use the Input encoding {{argv: [str], stdin: str|null, "
                      f"file: str|null}} (ids {_ids(bad_enc)})")
    pair_mrs = {p.get("mr") for p in pairs}
    if isinstance(mr_spec, list):
        spec_ids = [m.get("id") for m in mr_spec if isinstance(m, dict)]
        if len(spec_ids) != len(set(spec_ids)):
            errors.append("mr_spec.json: duplicate MR ids")
        if set(spec_ids) != pair_mrs:
            errors.append(f"mr_spec.json: MR ids {sorted(map(str, spec_ids))} differ from the MRs used in pairs.json "
                          f"{sorted(map(str, pair_mrs))}")
    elif mr_spec is not None:
        errors.append("mr_spec.json: must be a list of MR objects")
    mrs = meta.get("mrs")
    if isinstance(mrs, list) and set(mrs) != pair_mrs:
        errors.append(f"subject_meta.json: mrs {sorted(mrs)} differ from the MRs used in pairs.json {sorted(map(str, pair_mrs))}")
    return pairs


def _check_clean(clean: Any, pairs: List[Dict[str, Any]], errors: List[str]) -> Set[int]:
    if not isinstance(clean, dict):
        errors.append("clean.json: must map pair ids to {status, ...}")
        return set()
    expected = {str(p.get("id")) for p in pairs}
    if set(clean) != expected:
        miss, extra = expected - set(clean), set(clean) - expected
        errors.append(f"clean.json: keys differ from pair ids (missing {_ids(miss) or '-'}; extra {_ids(extra) or '-'})")
    bad = [k for k, v in clean.items() if not isinstance(v, dict) or v.get("status") not in CLEAN_STATUSES]
    if bad:
        errors.append(f"clean.json: {len(bad)} entries with an unknown status (ids {_ids(bad)}); allowed {sorted(CLEAN_STATUSES)}")
    return {int(k) for k, v in clean.items() if isinstance(v, dict) and v.get("status") == "pass" and str(k).isdigit()}


def cell_status_from_lists(rec: Dict[str, Any]) -> Dict[str, str]:
    """The non-pass cells of a mutant record from its outcome lists: a timeout wins over a crash, a crash over a violated
    MR (a pair in both kills and crashes is a crash). Lists cannot tell output_cap from crash: that needs the side's
    signal (cell_status written by the packer). Older key names (killing_tests, timeouts) are read too."""
    st = {str(p): "violated" for key in ("kills", "killing_tests") for p in rec.get(key) or []}
    st.update({str(p): "crash" for p in rec.get("crashes") or []})
    st.update({str(p): "timeout" for key in ("timedout", "timeouts") for p in rec.get(key) or []})
    return st


def _check_cell_status(name: str, rec: Dict[str, Any], valid: Set[int], errors: List[str]) -> None:
    """cell_status is optional; when present it must agree with the outcome lists that older readers use."""
    st = rec.get("cell_status")
    if st is None:
        return
    if not isinstance(st, dict) or not all(str(k).isdigit() for k in st):
        errors.append(f"{name}: cell_status must map pair ids to statuses")
        return
    bad = {v for v in st.values() if v not in CELL_STATUSES[1:]}
    if bad:
        errors.append(f"{name}: cell_status has unknown values {sorted(map(str, bad))}; allowed {list(CELL_STATUSES[1:])}")
    off = {int(k) for k in st} - valid
    if off:
        errors.append(f"{name}: cell_status on {len(off)} pairs that are not valid (ids {_ids(off)})")
    def cells(*vals: str) -> Set[int]:
        return {int(k) for k, v in st.items() if v in vals}

    kills, crashes, timedout = (set(rec.get(k) or []) for k in OUTCOME_KEYS)
    for label, got, want in (("violated", cells("violated"), kills - crashes - timedout),
                             ("crash/output_cap", cells("crash", "output_cap"), crashes - timedout),
                             ("timeout", cells("timeout"), timedout)):
        if got != want:
            errors.append(f"{name}: cell_status {label} cells disagree with the kills/crashes/timedout lists "
                          f"(only in cell_status: {_ids(got - want) or '-'}; only in the lists: {_ids(want - got) or '-'})")


def _check_outcomes(name: str, rec: Dict[str, Any], valid: Set[int], errors: List[str]) -> None:
    for key in OUTCOME_KEYS:
        cells = rec.get(key)
        if not isinstance(cells, list) or not all(_is_int(c) for c in cells):
            errors.append(f"{name}: '{key}' must be a list of pair ids (non-negative integers)")
            continue
        off = set(cells) - valid
        if off:
            errors.append(f"{name}: {key} on {len(off)} pairs that are not valid (ids {_ids(off)})")
    _check_cell_status(name, rec, valid, errors)


def _check_mutants(recs: Any, meta: Dict[str, Any], valid: Set[int], errors: List[str]) -> List[Dict[str, Any]]:
    if not isinstance(recs, list):
        errors.append("mutants_all.json: must be a list of mutant records")
        return []
    not_obj = [i for i, r in enumerate(recs) if not isinstance(r, dict)]
    if not_obj:
        errors.append(f"mutants_all.json: {len(not_obj)} entries are not objects (positions {_ids(not_obj)})")
        return []
    mids = [r.get("mid") for r in recs]
    if len(set(mids)) != len(mids):
        errors.append("mutants_all.json: duplicate mid values")
    n_err = len(errors)
    for r in recs:
        _check_outcomes(f"mutants_all.json: mutant {r.get('mid')}", r, valid, errors)
        if len(errors) - n_err >= MAX_LISTED:
            errors.append("mutants_all.json: further mutant errors not listed")
            break
    return recs


def _check_counts(meta: Dict[str, Any], pairs, valid: Set[int], recs, errors: List[str]) -> None:
    counts = meta.get("counts")
    if not isinstance(counts, dict):
        return
    actual = {"pairs": len(pairs), "valid_pairs": len(valid), "invalid_pairs": len(pairs) - len(valid), "mutants_run": len(recs)}
    for k, v in actual.items():
        if k in counts and counts[k] != v:
            errors.append(f"subject_meta.json: counts.{k} = {counts[k]} but the data has {v}")
    if (all(_is_int(counts.get(k)) for k in ("mutants_population", "mutants_run"))
            and counts["mutants_run"] > counts["mutants_population"]):
        errors.append("subject_meta.json: counts.mutants_run exceeds counts.mutants_population")


def _check_population(pop: Any, meta: Dict[str, Any], recs: List[Dict[str, Any]], errors: List[str]) -> None:
    """population.json as the packer writes it: {population: int, run_set: {rule, size, mids, ...}, mull}."""
    if pop is None:
        return
    if not isinstance(pop, dict) or not _is_int(pop.get("population")) or not isinstance(pop.get("run_set"), dict):
        errors.append("population.json: must hold 'population' (integer) and 'run_set' (object)")
        return
    run_set: Dict[str, Any] = pop["run_set"]
    if not isinstance(run_set.get("rule"), str) or not _is_int(run_set.get("size")) or not isinstance(run_set.get("mids"), list):
        errors.append("population.json: run_set needs 'rule' (string), 'size' (integer) and 'mids' (list)")
        return
    c = meta.get("counts")
    counts: Dict[str, Any] = c if isinstance(c, dict) else {}
    if run_set["size"] != len(recs) or (_is_int(counts.get("mutants_run")) and counts["mutants_run"] != run_set["size"]):
        errors.append(f"population.json: run_set.size {run_set['size']}, counts.mutants_run {counts.get('mutants_run')} "
                      f"and the {len(recs)} mutant records must agree")
    if sorted(run_set["mids"], key=str) != sorted((r.get("mid") for r in recs), key=str):
        errors.append("population.json: run_set.mids differ from the mids in mutants_all.json")
    if _is_int(counts.get("mutants_population")) and counts["mutants_population"] != pop["population"]:
        errors.append(f"population.json: population {pop['population']} differs from counts.mutants_population "
                      f"{counts['mutants_population']}")


def _check_faults(root: Path, valid: Set[int], errors: List[str]) -> None:
    fdir = root / "faults"
    if not fdir.is_dir():
        return
    for f in sorted(fdir.glob("*.json")):
        rec = _load(root, f"faults/{f.name}", errors)
        if not isinstance(rec, dict):
            continue
        _check_outcomes(f"faults/{f.name}", rec, valid, errors)
        if f.stem == "orig" and (rec.get("kills") or rec.get("crashes")):
            errors.append("faults/orig.json: the control build of the original program must kill nothing")


def _check_coverage(npz, emeta: Any, valid: Set[int], errors: List[str]) -> None:
    if not isinstance(emeta, dict):
        errors.append("elements_meta.json: must be an object with n_line, n_branch, n_func")
        return
    n = {k: emeta.get(f"n_{k}") for k in ("line", "branch", "func")}
    if not all(isinstance(v, int) and v >= 0 for v in n.values()):
        errors.append(f"elements_meta.json: n_line, n_branch, n_func must be non-negative integers (got {n})")
        return
    files = set(npz.files)
    missing = [f"{p}_{s}_{k}" for p in sorted(valid) for s in "ab" for k in COV_KINDS if f"{p}_{s}_{k}" not in files]
    if missing:
        errors.append(f"elements.npz: {len(missing)} coverage arrays of valid pairs are absent (e.g. {_ids(missing)}); "
                      "zero coverage is stored as an empty array")
    out, not_int = [], []
    for p in sorted(valid):
        for s in "ab":
            for k in ("line", "branch", "func"):
                key = f"{p}_{s}_{k}"
                if key in files:
                    arr = npz[key]
                    if arr.size and not np.issubdtype(arr.dtype, np.integer):
                        not_int.append(key)
                    elif arr.size and (arr.min() < 0 or arr.max() >= n[k]):
                        out.append(key)
    if not_int:
        errors.append(f"elements.npz: {len(not_int)} coverage arrays are not integer indices (e.g. {_ids(not_int)})")
    if out:
        errors.append(f"elements.npz: {len(out)} arrays index outside the element universe (e.g. {_ids(out)})")


def _check_expected(npz, emeta: Dict[str, Any], expected: Any, pairs, valid: Set[int], recs, errors: List[str]) -> None:
    """Recompute every row of expected_metrics.json with the formulas stated in that file."""
    if not isinstance(expected, dict) or not isinstance(expected.get("rows"), list):
        errors.append("expected_metrics.json: must hold a 'rows' list")
        return
    n = {"line": emeta["n_line"], "branch": emeta["n_branch"], "func": emeta["n_func"]}
    rows = expected["rows"]
    bad = [i for i, r in enumerate(rows) if not isinstance(r, dict) or not isinstance(r.get("mr"), str)
           or not _is_int(r.get("suite")) or any(not isinstance(r.get(k), (int, float)) or isinstance(r.get(k), bool)
                                                 for k in ROW_FIELDS)]
    if bad:
        errors.append(f"expected_metrics.json: {len(bad)} rows lack mr, suite or a numeric {list(ROW_FIELDS)} "
                      f"(positions {_ids(bad)})")
        return
    # one row per (MR, original suite 1..10) that has valid pairs, as the packer writes them
    need = {(p.get("mr"), p.get("suite")) for p in pairs if p.get("id") in valid and p.get("suite") in SUITES}
    have = [(r["mr"], r["suite"]) for r in rows]
    dup = {g for g in have if have.count(g) > 1}
    miss, extra = need - set(have), set(have) - need
    if dup or miss or extra:
        errors.append(f"expected_metrics.json: rows must cover each (MR, suite) with valid pairs once "
                      f"(missing {_ids(miss) or '-'}; extra {_ids(extra) or '-'}; duplicate {_ids(dup) or '-'})")
        return
    kills = [set(r.get("kills", [])) for r in recs]
    crashes = [set(r.get("crashes", [])) for r in recs]
    worst, worst_row = 0.0, None
    for row in expected["rows"]:
        pids = [p["id"] for p in pairs if p.get("mr") == row.get("mr") and p.get("suite") == row.get("suite") and p["id"] in valid]
        u: Dict[str, Set[int]] = {k: set() for k in n}
        mc: Set[int] = set()
        for p in pids:
            sides = {s: {k: set(npz[f"{p}_{s}_{k}"].tolist()) if f"{p}_{s}_{k}" in npz.files else set() for k in n} for s in "ab"}
            mc |= sides["a"]["line"] ^ sides["b"]["line"]
            for s in "ab":
                for k in n:
                    u[k] |= sides[s][k]
        ids = set(pids)
        killed = sum(1 for ks in kills if ids & ks)
        mine = {"valid_pairs": len(pids), "line": len(u["line"]) / max(n["line"], 1),
                "branch": len(u["branch"]) / max(n["branch"], 1), "func": len(u["func"]) / max(n["func"], 1),
                "mc_line": len(mc) / max(n["line"], 1), "killed": killed,
                "crashed": sum(1 for cs in crashes if ids & cs), "ms": killed / max(len(recs), 1)}
        for k, v in mine.items():
            if k in row:  # always true after the field check above
                d = abs(float(row[k]) - v)
                if d > worst:
                    worst, worst_row = d, (row.get("mr"), row.get("suite"), k, row[k], v)
    if worst > TOLERANCE and worst_row is not None:
        mr, suite, k, stored, got = worst_row
        errors.append(f"expected_metrics.json: rows do not match the data (worst: mr {mr}, suite {suite}, {k} stored {stored}, "
                      f"recomputed {got})")


def check_schema_v1(subject_dir, check_expected: bool = True) -> List[str]:
    """All schema-v1 errors of one package directory (hashes are checked separately, see verify_manifest)."""
    root = Path(subject_dir)
    errors: List[str] = []
    missing = [f for f in REQUIRED_FILES if not (root / f).is_file()]
    if missing:
        errors.append(f"missing required files {missing}")
    meta = _load(root, "subject_meta.json", errors) if (root / "subject_meta.json").is_file() else None
    if not isinstance(meta, dict):
        return errors or ["subject_meta.json: must be a JSON object"]
    if not is_schema_v1(meta):
        errors.append(f"subject_meta.json: schema_version is {meta.get('schema_version')!r}, expected {SCHEMA_ID!r}")
        return errors
    _check_meta(meta, errors)

    def opt(name):
        return _load(root, name, errors) if (root / name).is_file() else None

    pairs = _check_pairs(opt("pairs.json"), opt("mr_spec.json"), meta, errors)
    valid = _check_clean(opt("clean.json"), pairs, errors)
    recs = _check_mutants(opt("mutants_all.json"), meta, valid, errors)
    _check_counts(meta, pairs, valid, recs, errors)
    _check_population(opt("population.json"), meta, recs, errors)
    _check_faults(root, valid, errors)
    emeta = opt("elements_meta.json")
    if (root / "elements.npz").is_file():
        try:
            with np.load(root / "elements.npz") as npz:
                _check_coverage(npz, emeta, valid, errors)
                if check_expected and (root / "expected_metrics.json").is_file() and isinstance(emeta, dict) and pairs:
                    _check_expected(npz, emeta, opt("expected_metrics.json"), pairs, valid, recs, errors)
        except Exception as e:
            errors.append(f"elements.npz: unreadable ({type(e).__name__}: {e})")
    return errors
