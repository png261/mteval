"""
MTEval dataset quality audit.

Replaces the former pass/fail "certification". An audit produces a report with

  * **errors**   -- hard defects that make the data unusable or untrustworthy
                    (missing files, hash mismatch, out-of-range indices, inconsistent counts,
                    kills on a mutant no pair reached, kills on invalid pairs ...);
  * **warnings** -- measured properties that bias results if ignored
                    (crash-contaminated kills, mostly unreachable mutants, common-path blindness,
                    crash-dominated mutants, a thin ground truth ...), each with its number;
  * **metrics**  -- every number behind a finding, so users can judge for themselves.

A report `passed` when it has no errors. There is no gold/silver rating: a pass count hides
which problem matters. The audit cannot prove that kills were really measured (self-consistent
fabricated data passes the structural checks), so provenance is reported, not certified.

Expected package layout (schema of MTEval v1 packages):
  subject_meta.json  pairs.json  clean.json  mutants_all.json  elements.npz  elements_meta.json
  MANIFEST.sha256    (+ the input files that pairs.json points to)
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

from mteval.data_loader.integrity import read_manifest, verify_manifest

ERROR, WARN, INFO = "error", "warn", "info"

REQUIRED_FILES = [
    "subject_meta.json", "pairs.json", "clean.json", "mutants_all.json",
    "elements.npz", "elements_meta.json", "MANIFEST.sha256",
]

# Thresholds behind the warnings (documented in docs/QUALITY_GATE.md).
MIN_KILLED_MUTANTS = 20          # fewer killed mutants: ground truth too thin to rank metrics
MAX_STRICT_LOSS = 0.10           # share of killed mutants killed only via kill-and-crash cells
MIN_REACHED_RATE = 0.50          # share of mutants executed by at least one pair
MAX_CRASH_DOMINATED = 0.01       # share of mutants crashing on >= 90% of the pairs
CRASH_DOMINATED_RATE = 0.90
MAX_IDENTICAL_ARM_RATE = 0.80    # share of pairs whose two arms cover exactly the same lines
MIN_MR_BALANCE = 0.20            # smallest / largest MR pair count
MIN_ELEMENTS = 100               # lines in the coverage universe
SAMPLE_PAIRS = 300               # pairs inspected in the (costly) coverage-array checks
SAMPLE_INPUTS = 1000             # pairs whose input files are compared


@dataclass(frozen=True)
class Finding:
    check_id: str
    level: str          # error | warn | info
    title: str
    message: str
    value: Any = None


@dataclass
class AuditReport:
    subject_id: str
    findings: List[Finding] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)
    duration_s: float = 0.0

    @property
    def errors(self) -> List[Finding]:
        return [f for f in self.findings if f.level == ERROR]

    @property
    def warnings(self) -> List[Finding]:
        return [f for f in self.findings if f.level == WARN]

    @property
    def passed(self) -> bool:
        return not self.errors

    def to_dict(self) -> Dict[str, Any]:
        return {
            "subject_id": self.subject_id, "passed": self.passed,
            "n_errors": len(self.errors), "n_warnings": len(self.warnings),
            "duration_s": round(self.duration_s, 3), "metrics": self.metrics,
            "findings": [vars(f) for f in self.findings],
        }


def _jsonable(v: Any) -> Any:
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    return v


def _read_json(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _arms(pair: Dict[str, Any]):
    a = pair.get("a", pair.get("input_a"))
    b = pair.get("b", pair.get("input_b"))
    return a, b


def _md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def audit_dataset(
    subject_dir,
    live_exec_test: bool = True,
    verify_hashes: bool = True,
) -> AuditReport:
    """
    Audit one subject directory. `live_exec_test` additionally loads it through `Subject` and
    evaluates a few metrics on a random suite (skip it for a purely static audit).
    """
    t0 = time.time()
    root = Path(subject_dir)
    rep = AuditReport(subject_id=root.name)
    add = lambda cid, level, title, msg, value=None: rep.findings.append(Finding(cid, level, title, msg, _jsonable(value)))
    m = rep.metrics

    # ---------------------------------------------------------------- 1. structure
    missing = [f for f in REQUIRED_FILES if not (root / f).is_file()]
    if missing:
        add("S1", ERROR, "Required files", f"missing: {missing}", missing)
    loaded: Dict[str, Any] = {}
    for name in ("subject_meta.json", "pairs.json", "clean.json", "mutants_all.json", "elements_meta.json"):
        if (root / name).is_file():
            try:
                loaded[name] = _read_json(root / name)
            except Exception as e:
                add("S2", ERROR, "Readable JSON", f"{name}: {type(e).__name__}: {e}")
    meta = loaded.get("subject_meta.json", {}) if isinstance(loaded.get("subject_meta.json"), dict) else {}
    pairs = loaded.get("pairs.json")
    clean = loaded.get("clean.json")
    mutants = loaded.get("mutants_all.json")
    emeta = loaded.get("elements_meta.json", {})
    if isinstance(mutants, dict):
        mutants = mutants.get("mutants", list(mutants.values()))
    rep.subject_id = str(meta.get("subject", root.name))

    # ---------------------------------------------------------------- 2. integrity
    if (root / "MANIFEST.sha256").is_file():
        listed = read_manifest(root / "MANIFEST.sha256")
        if verify_hashes:
            ok, errs = verify_manifest(root)
            m["manifest_files"] = len(listed)
            if not ok:
                sample = dict(list(errs.items())[:5])
                add("I1", ERROR, "SHA-256 manifest", f"{len(errs)} of {len(listed)} files fail: {sample}", len(errs))
        on_disk = {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}
        unlisted = sorted(on_disk - set(listed) - {"MANIFEST.sha256"})
        if unlisted:
            add("I2", WARN, "Files outside the manifest", f"{len(unlisted)} files are not covered by MANIFEST.sha256 (e.g. {unlisted[:3]})", len(unlisted))

    if not isinstance(pairs, list) or not pairs:
        if "pairs.json" in loaded:
            add("P0", ERROR, "Pairs", "pairs.json is empty or not a list")
        rep.duration_s = time.time() - t0
        return rep
    n = len(pairs)
    m["n_pairs"] = n

    # ---------------------------------------------------------------- 3. pairs
    ids = [p.get("id") for p in pairs]
    if sorted(i for i in ids if isinstance(i, int)) != list(range(n)):
        add("P1", ERROR, "Pair ids", f"ids must be unique and contiguous 0..{n - 1} (the loader indexes by id)")
    mr = [p.get("mr") for p in pairs]
    if any(x is None for x in mr):
        add("P2", ERROR, "MR labels", "some pairs have no 'mr' label")
    counts = {k: mr.count(k) for k in sorted(set(x for x in mr if x is not None))}
    m["pairs_per_mr"] = counts
    if counts and min(counts.values()) / max(counts.values()) < MIN_MR_BALANCE:
        add("P3", WARN, "MR balance", f"smallest MR has {min(counts.values())} pairs vs {max(counts.values())} for the largest: {counts}")
    if meta.get("pairs") is not None and int(meta["pairs"]) != n:
        add("P4", ERROR, "Pair count", f"subject_meta says {meta['pairs']} pairs, pairs.json has {n}")

    step = max(1, n // SAMPLE_INPUTS)
    missing_in, empty_in, same_in, checked = 0, 0, 0, 0
    for p in pairs[::step]:
        a, b = _arms(p)
        if isinstance(a, str) and isinstance(b, str):
            fa, fb = root / a, root / b
            if not (fa.is_file() and fb.is_file()):
                missing_in += 1
                continue
            checked += 1
            if fa.stat().st_size == 0 or fb.stat().st_size == 0:
                empty_in += 1
            if _md5(fa) == _md5(fb):
                same_in += 1
        elif a is not None and b is not None:
            checked += 1
            if a == b:
                same_in += 1
        else:
            missing_in += 1
    m["input_pairs_checked"] = checked
    if missing_in:
        add("P5", ERROR, "Pair inputs", f"{missing_in} sampled pairs reference missing input files", missing_in)
    if empty_in:
        add("P6", WARN, "Empty inputs", f"{empty_in} sampled pairs have a zero-byte input", empty_in)
    if checked:
        m["identical_input_pair_rate"] = round(same_in / checked, 4)
        if same_in:
            add("P7", WARN, "Trivial pairs", f"{same_in} of {checked} sampled pairs have identical source and follow-up input", same_in)

    # ---------------------------------------------------------------- 4. baseline
    invalid = set()
    if isinstance(clean, dict):
        invalid = {int(k) for k, v in clean.items() if isinstance(v, dict) and v.get("status") != "pass"}
        m["n_invalid_pairs"] = len(invalid)
        if len(clean) != n:
            add("B1", ERROR, "Baseline coverage", f"clean.json has {len(clean)} entries for {n} pairs")
        if len(invalid) > 0.05 * n:
            add("B2", WARN, "Invalid pairs", f"{len(invalid)} pairs ({len(invalid) / n:.1%}) fail on the unmutated program", len(invalid))

    # ---------------------------------------------------------------- 5. ground truth
    if not isinstance(mutants, list) or not mutants:
        if "mutants_all.json" in loaded:
            add("G0", ERROR, "Mutants", "mutants_all.json is empty")
    else:
        _audit_mutants(rep, add, meta, mutants, n, invalid, root)

    # ---------------------------------------------------------------- 6. coverage
    if (root / "elements.npz").is_file() and isinstance(emeta, dict):
        _audit_coverage(rep, add, root, emeta, n)

    # ---------------------------------------------------------------- 7. provenance
    if not any(k in meta for k in ("toolchain", "provenance")):
        add("V1", WARN, "Provenance", "subject_meta.json records no toolchain/provenance; how the kills were produced cannot be audited")
    else:
        m["toolchain"] = meta.get("toolchain") or meta.get("provenance")

    # ---------------------------------------------------------------- 8. usability
    if live_exec_test and not rep.errors:
        _audit_usability(rep, add, root)

    rep.duration_s = time.time() - t0
    return rep


def _audit_mutants(rep, add, meta, mutants, n, invalid, root) -> None:
    m = rep.metrics
    nm = len(mutants)
    m["n_mutants"] = nm
    mids = [str(r.get("id", r.get("mid"))) for r in mutants]
    if len(set(mids)) != nm:
        add("G1", ERROR, "Mutant ids", f"{nm - len(set(mids))} duplicate mutant ids")
    gt = meta.get("ground_truth") if isinstance(meta.get("ground_truth"), dict) else {}
    if gt.get("mutants") is not None and int(gt["mutants"]) != nm:
        add("G2", ERROR, "Mutant count", f"subject_meta says {gt['mutants']} mutants, mutants_all.json has {nm}")

    kill = np.zeros((nm, n), bool)
    crash = np.zeros((nm, n), bool)
    out_of_range = 0
    for i, r in enumerate(mutants):
        for key, tgt in (("kills", kill), ("crashes", crash), ("timeouts", crash), ("timedout", crash)):
            for p in r.get(key) or []:
                if isinstance(p, int) and 0 <= p < n:
                    tgt[i, p] = True
                else:
                    out_of_range += 1
    if out_of_range:
        add("G3", ERROR, "Pair indices", f"{out_of_range} kill/crash indices are outside 0..{n - 1}", out_of_range)

    bad_status = sorted({str(r.get("status")) for r in mutants} - {"ok"})
    m["mutant_statuses"] = {s: sum(1 for r in mutants if str(r.get("status")) == s) for s in sorted({str(r.get("status")) for r in mutants})}
    if bad_status:
        add("G4", INFO, "Mutant statuses", f"non-'ok' statuses present: {bad_status}")

    killed = np.asarray(kill.any(1))
    strict = kill & ~crash
    overlap = kill & crash
    m["n_killed_mutants"] = int(killed.sum())
    m["kill_cells"] = int(kill.sum())
    m["kill_crash_overlap_cells"] = int(overlap.sum())
    m["mutants_with_kill_crash_overlap"] = int(overlap.any(1).sum())
    only_via_overlap = int((killed & ~strict.any(1)).sum())
    m["n_killed_mutants_strict"] = int(strict.any(1).sum())
    m["killed_only_via_crash_cells"] = only_via_overlap
    if killed.sum() and only_via_overlap / killed.sum() > MAX_STRICT_LOSS:
        add("G5", WARN, "Crash-contaminated kills",
            f"{only_via_overlap} of {int(killed.sum())} killed mutants ({only_via_overlap / killed.sum():.0%}) are killed only through "
            f"(mutant, pair) cells that also crashed; {int(overlap.sum())} cells are both kill and crash. "
            f"Use kill_matrix_strict as ground truth or treat raw scores as an upper bound.", only_via_overlap)
    elif overlap.any():
        add("G5", INFO, "Kill/crash overlap", f"{int(overlap.sum())} cells are both kill and crash ({only_via_overlap} mutants depend on them)")

    if killed.sum() < MIN_KILLED_MUTANTS:
        add("G6", WARN, "Thin ground truth", f"only {int(killed.sum())} killed mutants (< {MIN_KILLED_MUTANTS}): too few to rank metrics reliably", int(killed.sum()))
    m["kill_rate"] = round(float(killed.mean()), 4)

    crash_rate = crash.mean(1)
    dom = int((crash_rate >= CRASH_DOMINATED_RATE).sum())
    m["crash_dominated_mutants"] = dom
    if dom / nm > MAX_CRASH_DOMINATED:
        add("G7", WARN, "Crash-dominated mutants", f"{dom} mutants ({dom / nm:.1%}) crash on >= {CRASH_DOMINATED_RATE:.0%} of the pairs; they are detected by any test and inflate crash-counting scores", dom)

    if all("reached" in r for r in mutants):
        reached = np.array([bool(r["reached"]) for r in mutants])
        m["reached_rate"] = round(float(reached.mean()), 4)
        m["kill_rate_among_reached"] = round(float(killed[reached].mean()), 4) if reached.any() else None
        impossible = int((killed & ~reached).sum())
        if impossible:
            add("G8", ERROR, "Kills on unreached mutants", f"{impossible} mutants are marked unreached but have kills", impossible)
        if reached.mean() < MIN_REACHED_RATE:
            add("G9", WARN, "Mostly unreachable mutants",
                f"only {reached.mean():.0%} of mutants are executed by any pair (kill rate among reached: {killed[reached].mean():.1%}); "
                f"scores over all mutants (MS_mt) are compressed, prefer MS_mt_rel or the reached subset", float(reached.mean()))

    if invalid:
        inv = np.fromiter(invalid, dtype=int)
        inv = inv[(inv >= 0) & (inv < n)]
        on_invalid = int(kill[:, inv].sum())
        m["kill_cells_on_invalid_pairs"] = on_invalid
        if on_invalid:
            level = ERROR if gt.get("restricted_to_valid_pairs") else WARN
            add("G10", level, "Kills on invalid pairs", f"{on_invalid} kill cells lie on pairs that already fail on the unmutated program", on_invalid)


def _audit_coverage(rep, add, root, emeta, n) -> None:
    m = rep.metrics
    z = np.load(root / "elements.npz")
    keys = set(z.files)
    n_line, n_branch, n_func = (int(emeta.get(k, 0) or 0) for k in ("n_line", "n_branch", "n_func"))
    m["n_lines"], m["n_branches"], m["n_funcs"] = n_line, n_branch, n_func
    if 0 < n_line < MIN_ELEMENTS:
        add("C1", WARN, "Small coverage universe", f"only {n_line} lines: coverage metrics are coarse (many ties)", n_line)
    missing = [i for i in range(n) for s in "ab" if f"{i}_{s}_line" not in keys]
    if missing:
        add("C2", ERROR, "Coverage arrays", f"{len(missing)} per-pair line arrays are missing (e.g. {missing[:3]})", len(missing))
        return
    sample = range(0, n, max(1, n // SAMPLE_PAIRS))
    oob, bad_hits, identical = 0, 0, 0
    for i in sample:
        la, lb = z[f"{i}_a_line"], z[f"{i}_b_line"]
        for s, arr in (("a", la), ("b", lb)):
            if arr.size and n_line and int(arr.max()) >= n_line:
                oob += 1
            h = z.get(f"{i}_{s}_hits") if f"{i}_{s}_hits" in keys else None
            if h is not None and (len(h) != len(arr) or (len(h) and int(h.min()) < 0)):
                bad_hits += 1
        for kind, limit in (("branch", n_branch), ("func", n_func)):
            for s in "ab":
                k = f"{i}_{s}_{kind}"
                if k in keys and limit:
                    arr = z[k]
                    if arr.size and int(arr.max()) >= limit:
                        oob += 1
        ha = z.get(f"{i}_a_hits") if f"{i}_a_hits" in keys else np.ones(len(la))
        hb = z.get(f"{i}_b_hits") if f"{i}_b_hits" in keys else np.ones(len(lb))
        if la.shape == lb.shape and np.array_equal(la, lb) and np.array_equal(ha, hb):
            identical += 1
    n_s = len(sample)
    if oob:
        add("C3", ERROR, "Coverage indices", f"{oob} sampled arrays index beyond the declared element universe", oob)
    if bad_hits:
        add("C4", ERROR, "Hit counts", f"{bad_hits} sampled hit arrays are negative or misaligned with their line arrays", bad_hits)
    m["identical_arm_rate"] = round(identical / n_s, 4)
    if identical / n_s > MAX_IDENTICAL_ARM_RATE:
        add("C5", WARN, "Common-path blindness", f"{identical / n_s:.0%} of sampled pairs cover exactly the same lines and hit counts in both arms; C_diff-style metrics have little to work with", identical / n_s)


def _audit_usability(rep, add, root) -> None:
    import warnings
    try:
        from mteval.core.subject import Subject
        from mteval.metrics.base import get_metric
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            sub = Subject(str(root))
            tel = sub.telemetry
            pool = len(tel["lines"]) if tel.get("lines") is not None else 0
            idx = np.random.default_rng(0).choice(pool, size=min(50, pool), replace=False)
            vals = {name: get_metric(name).compute(idx, tel) for name in ("C_stmt", "C_diff", "MS_mt")}
        rep.metrics["sample_metrics"] = {k: (None if np.isnan(v) else round(float(v), 4)) for k, v in vals.items()}
        nan = [k for k, v in vals.items() if np.isnan(v)]
        if nan:
            add("U1", ERROR, "Metrics on a sample suite", f"metrics return NaN on real data: {nan}", nan)
        const = [k for k, v in vals.items() if v == 0.0]
        if const:
            add("U2", WARN, "Zero-valued metrics", f"metrics are exactly 0.0 on a random 50-pair suite: {const}", const)
    except Exception as e:  # loading failure is itself the finding
        add("U3", ERROR, "Loader", f"Subject could not load/evaluate this package: {type(e).__name__}: {e}")
