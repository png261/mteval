"""Shared configuration and data helpers for the full v1 experiment (Team 2).

Everything that decides *what* is measured lives here, so the three scripts
(make_suites, score_metrics, meta_eval) can never disagree.
"""

from __future__ import annotations

import json
import os
import zlib
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

# ----------------------------------------------------------------------------- configuration
SUBJECTS = ["tcas", "totinfo", "replace", "schedule", "schedule2", "print_tokens", "print_tokens2",
            "grep", "sqlite", "duckdb", "z3"]
SEEDS = [42, 1337, 2026]          # PROTOCOL.md
KS = [25, 50, 100]                # PROTOCOL.md; Table IV uses k = 100
N_SUITES = 100                    # suites per (subject, seed, k, m)
MAIN_K = 100                      # Table IV
FIG2_SEED = 42                    # Figure 2 (all seeds are also reported)
GROUND_TRUTHS = ["MS_mt_rel_strict", "MS_mt_rel", "MS_mt", "MS_mt_min"]
MAIN_GT = "MS_mt_rel_strict"
SUBSET = os.environ.get("MTEVAL_SUBSET", "")      # "paper5": the 5 subjects of the paper
SUBSETS = {"paper5": ["sqlite", "duckdb", "tcas", "totinfo", "replace"]}
if SUBSET:
    SUBJECTS = [s for s in SUBJECTS if s in SUBSETS[SUBSET]]
SUFFIX = f"_{SUBSET}" if SUBSET else ""
META_NAME = "meta" + SUFFIX
BASELINE = "C_line"               # Delta-tau and partial Kendall are taken against line coverage
N_BOOT = 1000

HERE = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("MTEVAL_DATA_DIR", Path(__file__).resolve().parents[3] / "data"))
OUT_DIR = Path(os.environ.get("MTEVAL_OUT_DIR", str(HERE / "results")))


def subject_dir(name: str) -> Path:
    return DATA_DIR / "subjects" / name


def rng_for(*keys) -> np.random.Generator:
    """Deterministic generator from (seed, k, m, subject, ...): same keys -> same suites on any machine."""
    ints = [k if isinstance(k, int) else zlib.crc32(str(k).encode()) for k in keys]
    return np.random.default_rng(ints)


# ----------------------------------------------------------------------------- pairs
def load_pairs(name: str) -> Tuple[List[dict], np.ndarray, np.ndarray]:
    """(pairs, mr_of_row, valid_mask). Row index == pair id (checked)."""
    d = subject_dir(name)
    pairs = json.load(open(d / "pairs.json", encoding="utf-8"))
    clean = json.load(open(d / "clean.json", encoding="utf-8"))
    n = len(pairs)
    ids = [int(p["id"]) for p in pairs]
    if sorted(ids) != list(range(n)):
        raise ValueError(f"{name}: pair ids are not 0..{n - 1}")
    mr = np.empty(n, dtype=object)
    valid = np.zeros(n, dtype=bool)
    for p in pairs:
        i = int(p["id"])
        mr[i] = str(p["mr"])
        valid[i] = clean.get(str(i), {}).get("status") == "pass"
    return pairs, mr, valid


def valid_pairs_by_mr(name: str) -> Dict[str, np.ndarray]:
    _, mr, valid = load_pairs(name)
    return {m: np.flatnonzero(valid & (mr == m)) for m in sorted(set(mr))}


# ----------------------------------------------------------------------------- faults (binary outcome)
def load_faults(name: str, n_pairs: int, valid: np.ndarray) -> Tuple[List[str], np.ndarray]:
    """(fault_ids, detect) with detect bool (n_faults, n_pairs).

    SIR seeded faults: faults/v*.json (orig.json and unbuilt versions skipped); a pair detects a
    fault strictly: listed in `kills` and not in `crashes` / `timedout` (same rule as the ground truth).
    SQLite real bugs: realbugs.json, status 'ok', pairs listed in `detect`.
    Only valid pairs can detect. Subjects without faults return an empty matrix.
    """
    d = subject_dir(name)
    ids: List[str] = []
    rows: List[np.ndarray] = []
    fdir = d / "faults"
    if fdir.is_dir():
        for f in sorted(fdir.glob("*.json"), key=lambda p: (len(p.stem), p.stem)):
            rec = json.load(open(f, encoding="utf-8"))
            if f.stem == "orig" or not rec.get("built", True):
                continue
            hit = set(rec.get("kills") or []) - set(rec.get("crashes") or []) - set(rec.get("timedout") or [])
            row = np.zeros(n_pairs, dtype=bool)
            idx = [int(p) for p in hit if 0 <= int(p) < n_pairs]
            row[idx] = True
            ids.append(f"{name}:{f.stem}")
            rows.append(row & valid)
    rb = d / "realbugs.json"
    if rb.exists():
        bugs = json.load(open(rb, encoding="utf-8"))
        items = bugs.items() if isinstance(bugs, dict) else enumerate(bugs)
        for key, rec in items:
            if not isinstance(rec, dict) or rec.get("status") != "ok":
                continue
            row = np.zeros(n_pairs, dtype=bool)
            idx = [int(p) for p in (rec.get("detect") or []) if 0 <= int(p) < n_pairs]
            row[idx] = True
            ids.append(f"{name}:bug{key}")
            rows.append(row & valid)
    detect = np.vstack(rows) if rows else np.zeros((0, n_pairs), dtype=bool)
    return ids, detect


def suites_path(name: str) -> Path:
    return OUT_DIR / "suites" / f"{name}.jsonl"


def scores_dir(name: str) -> Path:
    return OUT_DIR / "scores" / name


# Committed extracts of the score chunks (pack_scores.py), so the tests on single systems and the pooling analysis can be
# recomputed from a clone without the data packages. Rows keep the order of the chunk files.
MAIN_SCORES = HERE / "results" / "scores_main_k100.csv.gz"                # main run: k = 100, m = M_s, 300 suites per subject
POOLING_SCORES = HERE / "results_combo" / "scores_pooling_m1.csv.gz"      # combination run: k = 100, m = 1, 150 suites per MR


def chunk_scores(name: str, pattern: str, committed: Path):
    """Score rows of one subject: the chunks under MTEVAL_OUT_DIR when they exist, otherwise the committed extract."""
    import pandas as pd

    # round_trip: the default parser may change the last digit, which splits ties and shifts tau_b.
    files = sorted(f for f in scores_dir(name).glob(pattern) if ".tmp." not in f.name)
    if files:
        return pd.concat([pd.read_csv(f, float_precision="round_trip") for f in files])
    d = pd.read_csv(committed, float_precision="round_trip")
    return d[d["subject"] == name].reset_index(drop=True)
