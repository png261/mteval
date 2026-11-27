"""Raw test inputs of every MT pair, for the input-based metrics (TSDm, TD_tfidf, TD_lexical).

Packages describe each side of a pair in one of three ways (see the dataset slides / fetch_sir.sh):

* a list of values (tcas): the command-line arguments, joined with spaces;
* a path string (DBMS): a file inside the package, e.g. ``sql/sqlite/.../a/1/x.sql``;
* a dict ``{"args": [...], "stdin": ...}`` (SIR): arguments plus a stdin file, where
  ``inputs:<p>`` is a SIR input under ``sir/<program>/inputs/<p>`` (downloaded by fetch_sir.sh, not
  redistributed) and ``fu:<name>`` is a follow-up input shipped in the package's ``fu/`` folder.

The text of a side is its arguments, a newline, then its stdin content. If any input cannot be
resolved, nothing is returned (the metrics then return NaN) rather than a partial pool.

In the DBMS packages every input file starts with the same database-state setup that SQLancer replays
before the query (88 KB for SQLite, also shipped as ``prefix.sql``; 11.7 KB for DuckDB). It is
identical for all tests, so it carries no diversity, and being longer than zlib's 32 KB window it would
make every NCD close to 1. For file inputs, the longest prefix shared by every input of the package
(cut back to a line boundary) is therefore dropped, keeping only the test-specific statements.
"""

import os
import warnings
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple


def _read(p: Path) -> Optional[str]:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _sir_roots(subject_dir: Path) -> List[Path]:
    roots = []
    env = os.environ.get("MTEVAL_SIR_DIR")
    if env:
        roots.append(Path(env))
    roots.append(subject_dir / "sir")
    found = []
    for r in roots:
        if r.is_dir():
            found.extend(sorted(p for p in r.glob("*/inputs") if p.is_dir()))
            if (r / "inputs").is_dir():
                found.append(r / "inputs")
    return found


def _stdin_text(ref: str, subject_dir: Path, sir_inputs: Sequence[Path]) -> Optional[str]:
    if ref.startswith("inputs:"):
        rel = ref[len("inputs:"):]
        for root in sir_inputs:
            text = _read(root / rel)
            if text is not None:
                return text
        return None
    if ref.startswith("fu:"):
        return _read(subject_dir / "fu" / ref[len("fu:"):])
    return ref  # literal stdin


def side_text(side: Any, subject_dir: Path, sir_inputs: Sequence[Path]) -> Optional[str]:
    """Text of one side of a pair, or None when it cannot be resolved."""
    if side is None:
        return None
    if isinstance(side, (list, tuple)):
        return " ".join(str(v) for v in side)
    if isinstance(side, str):
        return _read(subject_dir / side)
    if isinstance(side, dict):
        args = " ".join(str(v) for v in side.get("args", []) or [])
        stdin = side.get("stdin")
        if stdin is None:
            return args
        text = _stdin_text(str(stdin), subject_dir, sir_inputs)
        return None if text is None else args + "\n" + text
    return str(side)


def load_pair_inputs(subject_dir: Path, pairs: Sequence[Dict[str, Any]], n_pool: int) -> Optional[List[Tuple[str, str]]]:
    """(source text, follow-up text) for every pair index 0..n_pool-1, or None if any is missing."""
    if not pairs or n_pool <= 0 or not all(isinstance(p, dict) and "a" in p and "b" in p for p in pairs):
        return None
    subject_dir = Path(subject_dir)
    sir_inputs = _sir_roots(subject_dir)
    out: List[Optional[Tuple[str, str]]] = [None] * n_pool
    missing = 0
    for pos, p in enumerate(pairs):
        try:
            idx = int(p.get("id", pos))
        except (TypeError, ValueError):
            idx = pos
        if not 0 <= idx < n_pool:
            continue
        a, b = side_text(p["a"], subject_dir, sir_inputs), side_text(p["b"], subject_dir, sir_inputs)
        if a is None or b is None:
            missing += 1
            continue
        out[idx] = (a, b)
    if missing or any(x is None for x in out):
        warnings.warn(f"{subject_dir.name}: {missing or sum(x is None for x in out)} pair inputs could not be resolved "
                      f"(SIR subjects need fetch_sir.sh or MTEVAL_SIR_DIR); input-based metrics will return NaN")
        return None
    resolved = [p for p in out if p is not None]  # no None remains: the check above returned early
    if all(isinstance(p["a"], str) and isinstance(p["b"], str) for p in pairs):
        resolved = strip_shared_prefix(resolved)
    return resolved


def strip_shared_prefix(pairs: List[Tuple[str, str]]) -> List[Tuple[str, str]]:
    """Drop the longest prefix common to every text, cut back to just after a newline."""
    texts = [t for pair in pairs for t in pair]
    if len(texts) < 2:
        return pairs
    common = os.path.commonprefix(texts)
    cut = common.rfind("\n") + 1
    if cut <= 0:
        return pairs
    return [(a[cut:], b[cut:]) for a, b in pairs]
