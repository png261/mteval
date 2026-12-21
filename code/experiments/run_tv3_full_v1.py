"""TV3 (fault + diversity metrics, extras meta-metrics) on the 11 published v1 subjects.

Shared Team 2 protocol, same as experiments/full_v1 on branch dmduc_20262087M (the suite generator is a copy, so the
suites are identical for the same packages):

  valid pairs only (clean.json status "pass"); N = 100 suites per (subject, seed, k, m); seeds {42, 1337, 2026};
  k in {25, 50, 100}; m = 1..Ms MRs, all MR combinations used in turn; floor(k/m) pairs per MR, remainder at random.
  Ground truth MS_mt_rel_strict (checks: MS_mt_rel, MS_mt, MS_mt_min); baseline C_line.
  Main table: k = 100, m = Ms, 3 seeds pooled: tau_b, partial tau | C_line, Delta-tau (bootstrap over suites, B = 1000,
  Holm per subject), DerSimonian-Laird pooled tau; size control (k pooled, seed 42); per-fault binary outcome.

    python experiments/run_tv3_full_v1.py prepare   # per-subject arrays (data: MTEVAL_DATA_DIR/subjects/<id>)
    python experiments/run_tv3_full_v1.py verify    # fast scorers == library metrics on sample suites
    python experiments/run_tv3_full_v1.py score     # resumable: finished chunks are skipped
    python experiments/run_tv3_full_v1.py meta      # CSV tables in experiments/outputs/tv3_full_v1/
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import pickle
import time
import warnings
import zlib
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")  # one BLAS thread per worker process

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from mteval.core.subject import Subject  # noqa: E402
from mteval.inference import dersimonian_laird_meta_analysis, holm_adjusted_pvalues  # noqa: E402
from mteval.meta_metrics import META_METRICS  # noqa: E402
from mteval.meta_metrics.extras import (fault_resolution, max_attainable_tau, paired_delta_tau,  # noqa: E402
                                        suite_normalized_effectiveness)
from mteval.metrics import METRIC_REGISTRY  # noqa: E402

SUBJECTS = ["tcas", "totinfo", "replace", "schedule", "schedule2", "print_tokens", "print_tokens2",
            "grep", "sqlite", "duckdb", "z3"]
SEEDS, KS, N_SUITES, MAIN_K, SIZE_SEED, N_BOOT = [42, 1337, 2026], [25, 50, 100], 100, 100, 42, 1000
MAIN_GT, BASELINE = "MS_mt_rel_strict", "C_line"
GTS = [MAIN_GT, "MS_mt_rel", "MS_mt", "MS_mt_min"]
ORACLE = ["MS_mt", "MS_mt_crash", "MS_mt_min", "MS_mt_rel", "MR_FDR", "MR_FDR_mr", "FDR_pair"]
FROM_KILLS = ["MR_FDR", "MR_FDR_mr", "FDR_pair", "MR_div"]  # library code, on the suite's slice of the kill matrix
INPUT_PAIR = ["TD_tfidf", "TD_lexical", "TD_levenshtein"]
COVERAGE = ["D_dist", "D_exec", "D_info", "A_comp"]
TV3 = ORACLE + ["MR_div", "D_dist", "D_exec", "D_info"] + INPUT_PAIR + ["TSDm", "A_comp"]
COLUMNS = [MAIN_GT, BASELINE] + TV3

OUT = Path(__file__).resolve().parent / "outputs" / "tv3_full_v1"
DATA = Path(os.environ.get("MTEVAL_DATA_DIR", Path.home() / ".cache" / "mteval"))
CACHE = DATA / "tv3_cache"
EPS = 1e-12


# ------------------------------------------------------------------ suites (copy of full_v1/make_suites.py)
def rng_for(*keys) -> np.random.Generator:
    return np.random.default_rng([k if isinstance(k, int) else zlib.crc32(str(k).encode()) for k in keys])


def build_suites(name, by_mr):
    mrs, rows = sorted(by_mr), []
    for seed in SEEDS:
        for k in KS:
            for m in range(1, len(mrs) + 1):
                combos = list(itertools.combinations(mrs, m))
                rng = rng_for(seed, k, m, name)
                order = rng.permutation(len(combos))
                for s in range(N_SUITES):
                    combo = combos[order[s % len(combos)]]
                    base, extra = divmod(k, m)
                    take = {mr: base for mr in combo}
                    for mr in rng.choice(combo, size=extra, replace=False):
                        take[mr] += 1
                    idx = []
                    for mr in combo:
                        if take[mr] > len(by_mr[mr]):
                            raise ValueError(f"{name}: MR {mr} has {len(by_mr[mr])} valid pairs, needs {take[mr]}")
                        idx.extend(rng.choice(by_mr[mr], size=take[mr], replace=False).tolist())
                    rows.append({"seed": seed, "k": k, "m": m, "suite_id": s, "mrs": "+".join(combo),
                                 "idx": sorted(int(i) for i in idx)})
    return rows


# ------------------------------------------------------------------ inputs of the v1 schema
def side_text(side, pkg: Path, roots: dict):
    """Text of one side: arguments, then stdin / file content. mteval/core/inputs.py still reads the pre-v1 keys."""
    def resolve(ref):
        for tag, bases in roots.items():
            if ref.startswith(tag + "/"):
                return next((b / ref[len(tag) + 1:] for b in bases if (b / ref[len(tag) + 1:]).is_file()), None)
        return None

    def read(p):
        return None if p is None or not p.is_file() else p.read_text(encoding="utf-8", errors="replace")

    parts = []
    if side.get("argv"):
        parts.append(" ".join(str(v) for v in side["argv"]))
    for key in ("stdin", "file"):
        ref = side.get(key)
        if ref is None:
            continue
        ref = str(ref)
        if ref.startswith("{"):
            text = read(resolve(ref))
        elif key == "file":
            text = read(pkg / ref)
        else:
            text = ref  # literal stdin
        if text is None:
            return None
        parts.append(text)
    # grep's arguments name one of 10 fixed corpus files ({files}/<name>). Like the shared DBMS setup, that corpus is
    # test environment (and far larger than zlib's 32 KB window): only the arguments (pattern, flags, name) are the input.
    return "\n".join(parts)


def load_inputs(pkg: Path, pairs, n_pool):
    roots = {"{pkg}": [pkg], "{inputs}": sorted(p for p in (pkg / "sir").glob("*/inputs") if p.is_dir())}
    out = [None] * n_pool
    for p in pairs:
        a, b = side_text(p["a"], pkg, roots), side_text(p["b"], pkg, roots)
        if a is None or b is None:
            return None, f"input of pair {p['id']} cannot be resolved"
        out[int(p["id"])] = (a, b)
    if all(p["a"].get("file") and p["b"].get("file") for p in pairs):
        from mteval.core.inputs import strip_shared_prefix  # the shared SQL / SMT setup carries no diversity
        out = strip_shared_prefix(out)
    return out, "ok"


# ------------------------------------------------------------------ prepare
def prepare(name: str) -> str:
    warnings.filterwarnings("ignore")
    t0 = time.time()
    pkg, out = DATA / "subjects" / name, CACHE / name
    out.mkdir(parents=True, exist_ok=True)
    s = Subject(str(pkg))
    tel = s.telemetry
    pairs = json.loads((pkg / "pairs.json").read_text(encoding="utf-8"))
    clean = json.loads((pkg / "clean.json").read_text(encoding="utf-8"))
    n = len(pairs)
    assert sorted(int(p["id"]) for p in pairs) == list(range(n)), "pair ids are not 0..n-1"
    valid = np.array([clean.get(str(i), {}).get("status") == "pass" for i in range(n)])
    mr = np.array([None] * n, dtype=object)
    for p in pairs:
        mr[int(p["id"])] = str(p["mr"])
    by_mr = {m: np.flatnonzero(valid & (mr == m)) for m in sorted(set(mr))}

    mv = np.asarray(tel["mutant_valid"], bool)
    for key, fname in (("kill_matrix", "kill"), ("kill_matrix_strict", "strict"), ("crash_matrix", "crash")):
        # stored (n_pairs, n_valid_mutants): a suite is a contiguous row slice
        np.save(out / f"{fname}.npy", np.ascontiguousarray((np.asarray(tel[key], bool)[mv] & valid[None, :]).T))
    np.save(out / "minimal.npy", np.asarray(tel["minimal_mask"], bool)[mv])

    # coverage as sparse index lists: columns 0..L-1 = source side, L..2L-1 = follow-up side
    npz = np.load(pkg / "elements.npz")
    n_line = tel["lines"].shape[2]
    ptr, idx, xptr, xidx = [0], [], [0], []
    for p in range(n):
        sides = []
        for side in "ab":
            key = f"{p}_{side}_line"
            ids = np.unique(npz[key]) if key in npz else np.empty(0, np.int64)
            sides.append(ids[(ids >= 0) & (ids < n_line)].astype(np.int32))
        idx.append(np.concatenate([sides[0], sides[1] + n_line]))
        xidx.append(np.setxor1d(*sides, assume_unique=True).astype(np.int32))
        ptr.append(ptr[-1] + len(idx[-1]))
        xptr.append(xptr[-1] + len(xidx[-1]))
    np.save(out / "cov_ptr.npy", np.array(ptr, np.int64))
    np.save(out / "cov_idx.npy", np.concatenate(idx))
    np.save(out / "xor_ptr.npy", np.array(xptr, np.int64))
    np.save(out / "xor_idx.npy", np.concatenate(xidx))

    inputs, input_note = load_inputs(pkg, pairs, n)
    if inputs is not None:
        itel = {"inputs": inputs}
        for met in INPUT_PAIR:  # per-pair values; a suite score is their mean (as the library does)
            m = METRIC_REGISTRY[met]()
            m.compute(np.arange(1), itel)
            np.save(out / f"{met}.npy", itel["_mteval_cache"][m._key])
        with open(out / "elements_tsdm.pkl", "wb") as f:
            pickle.dump([(a + b).encode("utf-8") for a, b in inputs], f)

    # per-fault detection (SIR seeded versions, strict kills; real bugs) as in full_v1/common.py
    fault_ids, faults = [], []
    for f in sorted((pkg / "faults").glob("*.json"), key=lambda p: (len(p.stem), p.stem)) if (pkg / "faults").is_dir() else []:
        rec = json.loads(f.read_text(encoding="utf-8"))
        if f.stem == "orig" or not rec.get("built", True):
            continue
        hit = set(rec.get("kills") or []) - set(rec.get("crashes") or []) - set(rec.get("timedout") or [])
        row = np.zeros(n, bool)
        row[[int(p) for p in hit if 0 <= int(p) < n]] = True
        fault_ids.append(f"{name}:{f.stem}")
        faults.append(row & valid)
    if (pkg / "realbugs.json").exists():
        bugs = json.loads((pkg / "realbugs.json").read_text(encoding="utf-8"))
        for key, rec in (bugs.items() if isinstance(bugs, dict) else enumerate(bugs)):
            if isinstance(rec, dict) and rec.get("status") == "ok":
                row = np.zeros(n, bool)
                row[[int(p) for p in (rec.get("detect") or []) if 0 <= int(p) < n]] = True
                fault_ids.append(f"{name}:bug{key}")
                faults.append(row & valid)
    np.save(out / "faults.npy", np.vstack(faults) if faults else np.zeros((0, n), bool))

    suites = build_suites(name, by_mr)
    with open(out / "suites.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in suites)
    info = {"subject": name, "n_pairs": n, "n_valid": int(valid.sum()), "Ms": len(by_mr), "mrs": sorted(by_mr),
            "n_mutants_valid": int(mv.sum()), "n_line": int(n_line), "n_suites": len(suites), "inputs": input_note,
            "killable_strict": int(np.load(out / "strict.npy").any(axis=0).sum()), "fault_ids": fault_ids,
            "has_mutant_line": "mutant_line" in tel}
    np.save(out / "mr.npy", mr.astype(str))
    if "mutant_line" in tel:
        np.save(out / "mutant_line.npy", np.asarray(tel["mutant_line"])[mv])
    (out / "info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    return (f"[prepare] {name:14s} pairs={n} valid={info['n_valid']} Ms={info['Ms']} mutants={info['n_mutants_valid']} "
            f"killable_strict={info['killable_strict']} lines={n_line} faults={len(fault_ids)} suites={len(suites)} "
            f"inputs={input_note} ({time.time() - t0:.0f}s)")


# ------------------------------------------------------------------ scoring
@lru_cache(maxsize=3)
def load(name: str) -> dict:
    d = CACHE / name
    c = {k: np.load(d / f"{k}.npy", mmap_mode="r") for k in
         ("kill", "strict", "crash", "minimal", "cov_ptr", "cov_idx", "xor_ptr", "xor_idx", "mr")}
    c["info"] = json.loads((d / "info.json").read_text(encoding="utf-8"))
    for key in ("strict", "kill"):
        c[f"killable_{key}"] = np.asarray(c[key]).any(axis=0)
    for met in INPUT_PAIR:
        if (d / f"{met}.npy").exists():
            c[met] = np.load(d / f"{met}.npy")
    with open(d / "suites.jsonl", encoding="utf-8") as f:
        c["suites"] = [json.loads(line) for line in f]
    return c


def ratio(num, den) -> float:
    return float(num / den) if den else float("nan")


def score_kills(c, s) -> dict:
    kill, strict, crash = c["kill"][s], c["strict"][s], c["crash"][s]  # (k, n_mutants)
    killed, sk = kill.any(axis=0), strict.any(axis=0)
    n_mut, minimal = kill.shape[1], c["minimal"]
    out = {MAIN_GT: ratio((sk & c["killable_strict"]).sum(), c["killable_strict"].sum()),
           "MS_mt": ratio(killed.sum(), n_mut),
           "MS_mt_crash": ratio((killed | crash.any(axis=0)).sum(), n_mut),
           "MS_mt_min": ratio((killed & minimal).sum(), minimal.sum()),
           "MS_mt_rel": ratio((killed & c["killable_kill"]).sum(), c["killable_kill"].sum())}
    tel = {"kill_matrix": kill.T, "crash_matrix": crash.T, "mr_ids": np.asarray(c["mr"][s])}
    local = np.arange(len(s))
    for met in FROM_KILLS:
        out[met] = METRIC_REGISTRY[met]().compute(local, tel)
    return out


def rows_of(ptr, idx, s):
    return [np.asarray(idx[ptr[i]:ptr[i + 1]]) for i in s]


def score_coverage(c, s) -> dict:
    """C_line, D_dist, D_exec, D_info, A_comp from sparse binary coverage (same formulas as the library)."""
    L, k = c["info"]["n_line"], len(s)
    N = 2 * L
    rows = rows_of(c["cov_ptr"], c["cov_idx"], s)
    counts = np.bincount(np.concatenate(rows), minlength=N)
    c_line = float(np.count_nonzero(counts[:L] + counts[L:]) / L)
    hit = counts[counts > 0].astype(float)
    d_info = float(-np.sum(hit / hit.sum() * np.log2(hit / hit.sum())) / np.log2(N)) if hit.size else 0.0
    p = hit / k
    std = np.sqrt(np.clip(p * (1 - p), 0, None))
    d_exec = float((std.sum() / N) / (std.max() + 1e-9)) if std.size else 0.0
    vary = (counts > 0) & (counts < k)  # constant columns add nothing to any pairwise distance
    pos = np.cumsum(vary) - 1
    y = np.zeros((k, int(vary.sum())), np.float32)
    for r, ids in enumerate(rows):
        y[r, pos[ids[vary[ids]]]] = 1.0
    gram = (y @ y.T).astype(float)
    size = np.diag(gram)
    dist = np.sqrt(np.clip(size[:, None] + size[None, :] - 2 * gram, 0, None))[np.triu_indices(k, 1)]
    d_dist = float(dist.mean() / (dist.max() + 1e-9))
    xor = np.concatenate(rows_of(c["xor_ptr"], c["xor_idx"], s))
    c_diff = len(np.unique(xor)) / L
    a_comp = 0.0 if c_diff + d_info == 0 else float(2 * c_diff * d_info / (c_diff + d_info))
    return {BASELINE: c_line, "D_dist": d_dist, "D_exec": d_exec, "D_info": d_info, "A_comp": a_comp}


def ncdl_fast(xs) -> float:
    """mteval.metrics.diversity.tsdm.ncdl, reusing the compressor state of the common prefix (same value)."""
    if len(xs) < 2:
        return 0.0
    gxs = [len(zlib.compress(x, 9)) for x in xs]
    sel = list(range(len(xs)))
    whole = len(zlib.compress(b"".join(xs), 9))
    best_ncd = -10.0
    while len(sel) >= 2:
        buf = memoryview(b"".join(xs[i] for i in sel))
        co, done, off = zlib.compressobj(9), 0, 0
        top, drop = -1, -1
        for pos, i in enumerate(sel):
            tail = co.copy()
            off += len(xs[i])
            g = done + len(tail.compress(buf[off:])) + len(tail.flush())
            if g > top:
                top, drop = g, pos
            done += len(co.compress(xs[i]))
        best_ncd = max(best_ncd, (whole - min(gxs[i] for i in sel)) / top)
        del sel[drop]
        whole = top
    return float(best_ncd)


TSDM_STEP = 10  # TSDm is far slower than the rest, so its 100-suite cells are split over workers


def chunk_path(name, part, key, lo=None):
    tail = "" if lo is None else f"_p{lo:03d}"
    return OUT / "scores" / name / f"{part}_s{key[0]}_k{key[1]}_m{key[2]}{tail}.csv.gz"


def score_chunk(task):
    """part 'main' (everything but TSDm) or 'tsdm', for one (subject, seed, k, m): 100 suites, or TSDM_STEP from lo."""
    warnings.filterwarnings("ignore")
    name, part, key, lo = task
    t0 = time.time()
    c = load(name)
    suites = [r for r in c["suites"] if (r["seed"], r["k"], r["m"]) == key]
    elements = None
    if lo is not None:
        suites = suites[lo:lo + TSDM_STEP]
    if part == "tsdm":
        with open(CACHE / name / "elements_tsdm.pkl", "rb") as f:
            elements = pickle.load(f)
    rows = []
    for r in suites:
        s = np.asarray(r["idx"], np.intp)
        row = {"subject": name, "seed": r["seed"], "k": r["k"], "m": r["m"], "suite_id": r["suite_id"], "mrs": r["mrs"]}
        if part == "tsdm":
            row["TSDm"] = ncdl_fast([elements[i] for i in s])
        else:
            row.update(score_kills(c, s))
            row.update(score_coverage(c, s))
            for met in INPUT_PAIR:
                row[met] = float(c[met][s].mean()) if met in c else np.nan
        rows.append(row)
    path = chunk_path(name, part, key, lo)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name("tmp_" + path.name)
    pd.DataFrame(rows).to_csv(tmp, index=False)
    tmp.replace(path)
    return task, time.time() - t0


def score(subjects, jobs, parts, which_m="all"):
    tasks = []
    for name in subjects:
        info = json.loads((CACHE / name / "info.json").read_text(encoding="utf-8"))
        for part in parts:
            if part == "tsdm" and not (CACHE / name / "elements_tsdm.pkl").exists():
                continue
            for key in itertools.product(SEEDS, KS, range(1, info["Ms"] + 1)):
                # 'full': suites with every MR (what the main table, size control and binary outcome use)
                if part == "tsdm" and which_m != "all" and (key[2] == info["Ms"]) != (which_m == "full"):
                    continue
                if chunk_path(name, part, key).exists():
                    continue
                for lo in (range(0, N_SUITES, TSDM_STEP) if part == "tsdm" else [None]):
                    if not chunk_path(name, part, key, lo).exists():
                        tasks.append((name, part, key, lo))
    # cheap work first (small k, SIR subjects), so most of the table exists early
    tasks.sort(key=lambda t: (t[1] == "tsdm", t[2][1], SUBJECTS.index(t[0])))
    print(f"[score] {len(tasks)} chunks, {jobs} workers", flush=True)
    if os.name == "nt":  # long run: ask Windows not to sleep while this process is alive (no setting is changed)
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)  # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
    t0 = time.time()
    with ProcessPoolExecutor(jobs) as ex:
        futures = [ex.submit(score_chunk, t) for t in tasks]
        for i, fut in enumerate(as_completed(futures), 1):
            (name, part, key, _), sec = fut.result()
            if i % 100 == 0 or i == len(tasks):
                print(f"[score] {i}/{len(tasks)} {name} {part} seed,k,m={key} {sec:.0f}s (elapsed {(time.time() - t0) / 60:.1f} min)",
                      flush=True)


# ------------------------------------------------------------------ verify
def verify(subjects, n_check=4):
    """The fast scorers must equal the library metrics, computed on the library's own telemetry."""
    from mteval.metrics.diversity.tsdm import ncdl
    from mteval.metrics.fault._mutation import valid_mask
    worst = {}
    for name in subjects:
        warnings.filterwarnings("ignore")
        pkg = DATA / "subjects" / name
        s = Subject(str(pkg))
        c = load(name)
        n = c["info"]["n_pairs"]
        clean = json.loads((pkg / "clean.json").read_text(encoding="utf-8"))
        valid = np.array([clean.get(str(i), {}).get("status") == "pass" for i in range(n)])
        tel = dict(s.telemetry)
        for key in ("kill_matrix", "kill_matrix_strict", "crash_matrix"):
            tel[key] = np.asarray(tel[key], bool) & valid[None, :]
        inputs, _ = load_inputs(pkg, s.pairs, n)
        if inputs is not None:
            tel["inputs"] = inputs
        picks = [r for r in c["suites"] if r["seed"] == SEEDS[0] and r["suite_id"] == 0 and r["m"] == c["info"]["Ms"]]
        picks += [r for r in c["suites"] if r["seed"] == SEEDS[0] and r["suite_id"] == 1 and r["m"] == 1 and r["k"] == 25]
        for r in picks[:n_check]:
            idx = np.asarray(r["idx"], np.intp)
            fast = {**score_kills(c, idx), **score_coverage(c, idx)}
            for met in INPUT_PAIR:
                fast[met] = float(c[met][idx].mean()) if met in c else np.nan
            for met, val in fast.items():
                if met == MAIN_GT:
                    det = tel["kill_matrix_strict"][valid_mask(tel, len(tel["kill_matrix_strict"]))]
                    ref = ratio((det[:, idx].any(axis=1) & det.any(axis=1)).sum(), det.any(axis=1).sum())
                else:
                    ref = METRIC_REGISTRY[met]().compute(idx, tel)
                diff = 0.0 if (np.isnan(val) and np.isnan(ref)) else abs(val - ref)
                worst[met] = max(worst.get(met, 0.0), diff)
        if inputs is not None:
            elems = [(a + b).encode("utf-8") for a, b in inputs]
            small = [r for r in c["suites"] if r["k"] == 25][0]["idx"][:12]
            xs = [elems[i] for i in small]
            worst["TSDm"] = max(worst.get("TSDm", 0.0), abs(ncdl_fast(xs) - ncdl(xs)))
        print(f"[verify] {name}: max |fast - library| so far = {max(worst.values()):.2e}", flush=True)
    print("[verify] per metric:", {k: float(f"{v:.2e}") for k, v in worst.items()})
    assert max(worst.values()) < 1e-6, "fast scorer differs from the library"


# ------------------------------------------------------------------ meta-metrics
def defined(*arrs) -> bool:
    return all(len(a) >= 5 and np.all(np.isfinite(a)) and np.ptp(a) > EPS for a in arrs)


def tau(x, y) -> float:
    return META_METRICS["kendall_tau"].func(x, y, None) if defined(x, y) else float("nan")


def cols(df, *names):
    sub = df[list(names)].to_numpy(float)
    sub = sub[np.all(np.isfinite(sub), axis=1)]
    return [sub[:, i] for i in range(len(names))]


def read_scores(name):
    d = OUT / "scores" / name
    keys = ["subject", "seed", "k", "m", "suite_id", "mrs"]
    main = pd.concat([pd.read_csv(f) for f in sorted(d.glob("main_*.csv.gz"))], ignore_index=True)
    files = sorted(d.glob("tsdm_*.csv.gz"))
    if files:
        main = main.merge(pd.concat([pd.read_csv(f) for f in files], ignore_index=True), on=keys, how="left")
    else:
        main["TSDm"] = np.nan
    return main.sort_values(["seed", "k", "m", "suite_id"]).reset_index(drop=True)


def analyse(name):
    warnings.filterwarnings("ignore")
    from mteval.meta_metrics.size_control.fixed_size_kendall import fixed_size_kendall
    from mteval.meta_metrics.size_control.partial_kendall import partial_kendall
    df, c = read_scores(name), load(name)
    ms = c["info"]["Ms"]
    metrics = TV3 + [BASELINE]
    out = {"info": c["info"], "status": []}
    for met in metrics:
        v = df[met].to_numpy(float)
        out["status"].append({"subject": name, "metric": met, "status": "OK" if np.isfinite(v).any() else "Thieu",
                              "n_nan": int((~np.isfinite(v)).sum()), "n_suites": len(v),
                              "n_unique": int(len(np.unique(np.round(v[np.isfinite(v)], 12))))})

    rows = []
    for (seed, k, m), g in df.groupby(["seed", "k", "m"]):
        for gt in GTS:
            for met in metrics:
                if met == gt:
                    x = y = g[gt].to_numpy(float)
                    z = g[BASELINE].to_numpy(float)
                else:
                    x, y, z = cols(g, met, gt, BASELINE)
                p = float("nan")
                if defined(x, y):
                    p = partial_kendall(x, y, z) if defined(z) else tau(x, y)
                rows.append({"subject": name, "seed": seed, "k": k, "m": m, "gt": gt, "metric": met, "tau": tau(x, y),
                             "ptau_cline": p})
    out["tau_all"] = pd.DataFrame(rows)

    main_mask = (df["k"] == MAIN_K) & (df["m"] == ms)
    t4 = df[main_mask].reset_index(drop=True)
    rows = []
    for met in metrics:
        x, y, z = (t4[met].to_numpy(float), t4[MAIN_GT].to_numpy(float), t4[BASELINE].to_numpy(float))
        keep = np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
        x, y, z = x[keep], y[keep], z[keep]
        r = {"subject": name, "metric": met, "n": int(keep.sum()), "tau": tau(x, y), "ptau_cline": float("nan"),
             "delta_tau": np.nan, "ci_lo": np.nan, "ci_hi": np.nan, "p": np.nan,
             "mean_score": float(x.mean()) if x.size else np.nan}
        for gt in GTS[1:]:
            r[f"tau_{gt}"] = tau(*cols(t4, gt, gt)) if met == gt else tau(*cols(t4, met, gt))
        if defined(x, y):
            r["ptau_cline"] = partial_kendall(x, y, z) if defined(z) else r["tau"]
            for mm_name, mm in META_METRICS.items():
                if not mm.needs_sizes:
                    try:
                        r[f"mm_{mm_name}"] = float(mm.func(x, y, None))
                    except Exception:
                        r[f"mm_{mm_name}"] = np.nan
        if met != BASELINE and defined(x, y) and defined(z):
            d, (lo, hi), p = paired_delta_tau(x, z, y, n_boot=N_BOOT, seed=2026)
            r.update(delta_tau=d, ci_lo=lo, ci_hi=hi, p=p)
        rows.append(r)
    res = pd.DataFrame(rows)
    res["p_holm"] = holm_adjusted_pvalues(res["p"].to_numpy(float))
    out["table4"] = res

    det_all = np.load(CACHE / name / "faults.npy")
    bins = []
    if det_all.shape[0]:
        from scipy import stats
        suites = {(r["seed"], r["k"], r["m"], r["suite_id"]): r["idx"] for r in c["suites"]}
        det = np.array([det_all[:, suites[(r.seed, r.k, r.m, r.suite_id)]].any(axis=1) for r in t4.itertuples()])
        for met in metrics:
            x = t4[met].to_numpy(float)
            if not defined(x):
                continue
            usable = [j for j in range(det.shape[1]) if det[:, j].any() and not det[:, j].all()]
            pb = [stats.pointbiserialr(det[:, j], x).statistic for j in usable]
            ranks = stats.rankdata(x)
            rb = []
            for j in usable:
                n1 = det[:, j].sum()
                n0 = len(x) - n1
                auc = (ranks[det[:, j]].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
                rb.append(2 * auc - 1)
            bins.append({"subject": name, "metric": met, "point_biserial": np.mean(pb) if pb else np.nan,
                         "rank_biserial": np.mean(rb) if rb else np.nan, "n_used": len(usable), "n_faults": det.shape[1]})
    out["binary"] = pd.DataFrame(bins)

    sc = df[(df["m"] == ms) & (df["seed"] == SIZE_SEED)]
    rows = []
    for met in metrics:
        x, y, s = cols(sc, met, MAIN_GT, "k")
        ok = defined(x, y)
        rows.append({"subject": name, "metric": met, "tau_raw": tau(x, y),
                     "partial_tau_size": partial_kendall(x, y, s) if ok else np.nan,
                     "fixed_size_tau": fixed_size_kendall(x, y, s) if ok else np.nan,
                     "incremental_r2": META_METRICS["incremental_r2"].func(x, y, s) if ok else np.nan,
                     "logistic_gain": META_METRICS["logistic_gain"].func(x, y, s) if ok and 0 < (y > 0).sum() < len(y) else np.nan})
    out["size"] = pd.DataFrame(rows)

    gt = t4[MAIN_GT].to_numpy(float)
    extras = {"subject": name, **fault_resolution(gt), "max_attainable_tau": max_attainable_tau(gt)}
    extras["normalized_effectiveness"] = np.nan
    if c["info"]["has_mutant_line"]:
        s_obj = Subject(str(DATA / "subjects" / name))
        tel = {"kill_matrix": np.asarray(c["strict"]).T, "lines": s_obj.telemetry["lines"],
               "mutant_line": np.load(CACHE / name / "mutant_line.npy")}
        suites = {(r["seed"], r["k"], r["m"], r["suite_id"]): r["idx"] for r in c["suites"]}
        ne = [suite_normalized_effectiveness(suites[(r.seed, r.k, r.m, r.suite_id)], tel) for r in t4.itertuples()]
        extras["normalized_effectiveness"] = float(np.mean(ne))
    out["extras"] = extras
    return name, out


def meta(subjects, jobs):
    meta_dir = OUT / "meta"
    meta_dir.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(jobs) as ex:
        results = dict(ex.map(analyse, subjects))

    def cat(key):
        frames = [results[s][key] for s in subjects if len(results[s][key])]
        return pd.concat([pd.DataFrame(f) for f in frames], ignore_index=True)

    t4 = cat("table4")
    for key, fname in (("table4", "q2_per_subject"), ("tau_all", "tau_all"), ("binary", "binary_outcome"),
                       ("size", "size_control"), ("status", "bang5_status")):
        cat(key).to_csv(meta_dir / f"{fname}.csv", index=False)
    pd.DataFrame([results[s]["extras"] for s in subjects]).to_csv(meta_dir / "extras.csv", index=False)
    pd.DataFrame([results[s]["info"] for s in subjects]).drop(columns=["fault_ids", "mrs"]).to_csv(
        meta_dir / "subjects.csv", index=False)

    rows = []
    for met in TV3 + [BASELINE]:
        g = t4[t4["metric"] == met]
        res = dersimonian_laird_meta_analysis(g["tau"].tolist(), g["n"].tolist())
        sig = g[np.isfinite(g["p_holm"]) & (g["p_holm"] < 0.05)]
        row = {"metric": met, "oracle": met in ORACLE, "pooled_tau": res["pooled_rho"], "ci_lo": res["ci_95"][0],
               "ci_hi": res["ci_95"][1], "i2": res["i_squared"], "n_subjects": res["num_subjects"],
               "tau_min": g["tau"].min(), "mean_ptau_cline": g["ptau_cline"].mean(), "mean_delta_tau": g["delta_tau"].mean(),
               "n_better_than_cline": int((sig["delta_tau"] > 0).sum()), "n_worse_than_cline": int((sig["delta_tau"] < 0).sum())}
        for c_name in ("mm_auc_roc", "mm_saturation_rate", "mm_coeff_of_variation"):
            row[c_name[3:]] = g[c_name].mean() if c_name in g else np.nan
        for gt in GTS[1:]:
            row[f"pooled_tau_{gt}"] = dersimonian_laird_meta_analysis(g[f"tau_{gt}"].tolist(), g["n"].tolist())["pooled_rho"]
        rows.append(row)
    pooled = pd.DataFrame(rows).sort_values("pooled_tau", ascending=False)
    pooled.to_csv(meta_dir / "pooled.csv", index=False)
    print(pooled[["metric", "oracle", "pooled_tau", "ci_lo", "ci_hi", "mean_ptau_cline", "mean_delta_tau",
                  "n_better_than_cline", "n_worse_than_cline", "auc_roc"]].round(3).to_string(index=False))
    print("\n", t4.pivot(index="metric", columns="subject", values="tau")[subjects].round(3).to_string())
    print("\n", pd.read_csv(meta_dir / "extras.csv").round(3).to_string(index=False))
    print(f"\nwritten to {meta_dir}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["prepare", "verify", "score", "meta"])
    ap.add_argument("--subjects", nargs="+", default=SUBJECTS)
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 3))
    ap.add_argument("--parts", nargs="+", default=["main", "tsdm"])
    ap.add_argument("--m", choices=["all", "full", "rest"], default="all", help="TSDm only: suites with all MRs first")
    a = ap.parse_args()
    if a.step == "prepare":
        for name in a.subjects:
            print(prepare(name), flush=True)
    elif a.step == "verify":
        verify(a.subjects)
    elif a.step == "score":
        score(a.subjects, a.jobs, a.parts, a.m)
    else:
        meta(a.subjects, a.jobs)


if __name__ == "__main__":
    main()
