"""TV3 (fault + diversity metrics, extras meta-metrics) on the group-2 report subjects.

Setup shared by the whole group: k = 25, 100 suites per subject, seed = 0, ground truth = MS_mt.
For every (subject, metric) it writes the per-suite scores, the meta-metrics against MS_mt, and a status
(OK / Thieu) for report table 5; then the TV3 table 9 and the status of the extras meta-metrics (table 6).

    python experiments/run_tv3_evaluation.py                       # all 5 subjects
    python experiments/run_tv3_evaluation.py --subjects replace tcas
Outputs go to the git-ignored experiments/outputs/tv3/.
"""

import argparse
import json
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from mteval.core.subject import Subject
from mteval.meta_metrics.evaluate import evaluate_all
from mteval.meta_metrics.extras.fault_resolution import fault_resolution
from mteval.meta_metrics.extras.max_attainable_tau import max_attainable_tau
from mteval.meta_metrics.extras.normalized_effectiveness import normalized_effectiveness
from mteval.meta_metrics.extras.paired_delta_tau import paired_delta_tau

SUBJECTS = ["replace", "totinfo", "tcas", "sqlite", "duckdb"]
Q2_SUBJECTS = ["replace", "totinfo"]  # Q2/Q3 ranking is computed on these; the others are tracked only
GROUND_TRUTH = "MS_mt"
BASELINE = "C_stmt"  # baseline of paired_delta_tau (same one as the earlier Zenodo evaluation)
# TV3 metrics. text_div is three registered metrics (TD_*); the report has one row for it.
ORACLE = ["MS_mt", "MS_mt_crash", "MS_mt_min", "MS_mt_rel", "MR_FDR", "MR_FDR_mr", "FDR_pair", "A_comp"]
NON_ORACLE = ["MR_div", "D_dist", "D_exec", "D_info", "TD_tfidf", "TD_lexical", "TD_levenshtein", "TSDm"]
TV3_METRICS = ORACLE + NON_ORACLE
MM_COLUMNS = {"tau": "kendall_tau", "auc": "auc_roc", "saturation": "saturation_rate", "cv": "coeff_of_variation"}


def _v1_side_text(side, subject_dir: Path, sir_inputs):
    """Text of one side for the published v1 schema (None if it cannot be resolved).

    mteval/core/inputs.py still reads the pre-v1 keys (`args`, `inputs:` / `fu:`); the v1 packages use `argv`,
    `{inputs}/<p>` and `{pkg}/fu/<name>`. Applied here (library untouched), as run_zenodo_rerun.py does.
    """
    if isinstance(side, str):  # pre-v1 DBMS layout (a path string): handled by the library
        return None
    if side.get("file"):  # v1 DBMS: a file inside the package
        try:
            return (subject_dir / str(side["file"]).replace("{pkg}/", "", 1)).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None
    args = " ".join(str(v) for v in (side.get("argv") if side.get("argv") is not None else side.get("args")) or [])
    stdin = side.get("stdin")
    if stdin is None:
        return args
    stdin = str(stdin)
    if stdin.startswith("{pkg}/"):
        p = subject_dir / stdin[len("{pkg}/"):]
    elif stdin.startswith("{inputs}/"):
        rel = stdin[len("{inputs}/"):]
        p = next((r / rel for r in sir_inputs if (r / rel).is_file()), None)
    else:
        return args + "\n" + stdin  # literal stdin
    try:
        return None if p is None else args + "\n" + p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def patch_inputs(subject: Subject) -> str:
    """Rebuild telemetry['inputs'] for v1 SIR packages. Unresolvable inputs -> no 'inputs' key (metrics give NaN)."""
    import os

    from mteval.core.inputs import _sir_roots
    pairs = subject.pairs
    if not (isinstance(pairs, list) and pairs and isinstance(pairs[0].get("a"), dict)):
        return "library loader"
    n_pool = subject._pool_size()
    roots = _sir_roots(subject.path)
    sir_extra = Path(os.environ.get("MTEVAL_SIR_DIR", Path.home() / ".cache" / "mteval" / "sir_extra" / subject.subject_id))
    if sir_extra.is_dir():
        roots += sorted(p for p in sir_extra.glob("**/inputs") if p.is_dir())
    out = [None] * n_pool
    for pos, p in enumerate(pairs):
        idx = int(p.get("id", pos))
        a, b = _v1_side_text(p["a"], subject.path, roots), _v1_side_text(p["b"], subject.path, roots)
        if a is None or b is None:
            subject.telemetry.pop("inputs", None)
            return "inputs NOT resolvable (SIR inputs missing) -> input metrics are NaN"
        out[idx] = (a, b)
    if all(isinstance(p["a"], dict) and p["a"].get("file") and p["b"].get("file") for p in pairs):
        from mteval.core.inputs import strip_shared_prefix  # shared SQL setup prefix carries no diversity
        out = strip_shared_prefix(out)
    subject.telemetry["inputs"] = out
    return "patched v1 loader"


def valid_pool(subject: Subject) -> np.ndarray:
    """Indices of pairs that passed the clean run (clean.json); every pair when the file is absent."""
    n = subject._pool_size()
    clean = subject._load_first_available(["clean.json"], default={})
    if not isinstance(clean, dict) or not clean:
        return np.arange(n)
    ok = [int(k) for k, v in clean.items() if str(k).isdigit() and isinstance(v, dict)
          and str(v.get("status", "")).lower() == "pass" and int(k) < n]
    return np.array(sorted(ok)) if ok else np.arange(n)


def draw_suites(pool: np.ndarray, n_suites: int, k: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return np.stack([rng.choice(pool, size=k, replace=False) for _ in range(n_suites)])


def score_metric(subject: Subject, name: str, suites: np.ndarray):
    """(scores per suite, error text, first warning text). Scores are NaN when the metric cannot run."""
    out = np.full(len(suites), np.nan)
    err, warn = "", ""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            for i, idx in enumerate(suites):
                out[i] = float(subject.evaluate_metric(name, idx))
        except Exception as e:  # report the failure, keep the run going
            err = f"{type(e).__name__}: {e}"
    if caught:
        warn = str(caught[0].message)[:160]
    return out, err, warn


def status_of(scores: np.ndarray, err: str):
    finite = np.isfinite(scores)
    n_unique = int(len(np.unique(np.round(scores[finite], 12)))) if finite.any() else 0
    if err:
        return "Thieu", n_unique, err
    if not finite.any():
        return "Thieu", 0, "all NaN"
    if n_unique == 1:
        return "OK", 1, "constant scores"
    return "OK", n_unique, ""


def run_subject(sid: str, n_suites: int, k: int, seed: int, out_dir: Path):
    t0 = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        subject = Subject(sid)
    print(f"[{sid}] inputs: {patch_inputs(subject)}", flush=True)
    pool = valid_pool(subject)
    suites = draw_suites(pool, n_suites, k, seed)
    print(f"[{sid}] pool={subject._pool_size()} valid={len(pool)} mutants={subject.num_mutants} "
          f"telemetry={sorted(subject.telemetry)}", flush=True)

    scores, notes, status, rows = {}, {}, {}, []
    for name in TV3_METRICS + [BASELINE]:
        scores[name], err, warn = score_metric(subject, name, suites)
        status[name], n_unique, why = status_of(scores[name], err)
        notes[name] = "; ".join(x for x in (why, warn) if x)
        print(f"  {name:<15} {status[name]:<6} unique={n_unique:<4} mean={np.nanmean(scores[name]) if np.isfinite(scores[name]).any() else float('nan'):.4f}"
              f" {notes[name][:90]}", flush=True)

    faults = scores[GROUND_TRUTH]
    for name in TV3_METRICS:
        row = {"subject": sid, "metric": name, "oracle": name in ORACLE, "status": status[name], "note": notes[name],
               "n_nan": int((~np.isfinite(scores[name])).sum()), "mean_score": float(np.nanmean(scores[name]))
               if np.isfinite(scores[name]).any() else np.nan}
        mm = {c: np.nan for c in MM_COLUMNS}
        if status[name] == "OK" and np.isfinite(faults).all():
            ok = np.isfinite(scores[name])
            try:
                res = evaluate_all(scores[name][ok], faults[ok])
                mm = {c: res.get(key, np.nan) for c, key in MM_COLUMNS.items()}
                row["all_meta_metrics"] = json.dumps({k_: float(v) for k_, v in res.items()})
            except Exception as e:
                row["note"] = (row["note"] + f"; meta-metrics: {type(e).__name__}: {e}").strip("; ")
        row.update(mm)
        rows.append(row)
    pd.DataFrame({m: scores[m] for m in scores}).to_csv(out_dir / f"suite_scores_{sid}.csv", index=False)

    # ---- extras meta-metrics (table 6)
    extras = {"fault_resolution": fault_resolution(faults), "max_attainable_tau": max_attainable_tau(faults)}
    tel = subject.telemetry
    kill, valid = tel.get("kill_matrix"), tel.get("mutant_valid")
    if kill is not None and valid is not None:
        reached = tel.get("mutant_reached")
        covered_mask = valid & reached if reached is not None else valid
        killed = [int((kill[:, idx][covered_mask].any(axis=1)).sum()) for idx in suites]
        ne = [normalized_effectiveness(kd, int(covered_mask.sum())) for kd in killed]
        extras["normalized_effectiveness"] = {"mean": float(np.mean(ne)), "covered_mutants": int(covered_mask.sum()),
                                              "note": "covered = mutants reached by the whole pool (no per-suite coverage)"}
    delta = {}
    if status[BASELINE] == "OK":
        for name in NON_ORACLE:
            if status[name] != "OK":
                continue
            try:
                d, ci, p = paired_delta_tau(scores[name], scores[BASELINE], faults)
                delta[name] = {"delta_tau": d, "ci95": list(ci), "p": p}
            except Exception as e:
                delta[name] = {"error": f"{type(e).__name__}: {e}"}
    extras["paired_delta_tau_vs_" + BASELINE] = delta
    extras["fix_location_overlap"] = {"status": "Khong", "why": "needs per-bug fix lines; the package has seeded mutants only (no real defects)"}
    (out_dir / f"extras_{sid}.json").write_text(json.dumps(extras, indent=1, default=float), encoding="utf-8")
    print(f"[{sid}] done in {time.time() - t0:.0f}s", flush=True)
    return rows, extras


def build_table9(df: pd.DataFrame) -> pd.DataFrame:
    """Report table 9: tau per Q2 subject, mean AUC, mean saturation, mean CV, rank among non-oracle metrics."""
    tbl = []
    for name in TV3_METRICS:
        d = df[df.metric == name]
        row = {"metric": name, "oracle": "Co" if name in ORACLE else ""}
        for sid in Q2_SUBJECTS:
            v = d[d.subject == sid]["tau"]
            row[f"tau_{sid}"] = float(v.iloc[0]) if len(v) else np.nan
        q2 = d[d.subject.isin(Q2_SUBJECTS)]
        row["auc_tb"], row["saturation"], row["cv"] = (float(q2[c].mean()) for c in ("auc", "saturation", "cv"))
        tbl.append(row)
    t = pd.DataFrame(tbl)
    tau_cols = [f"tau_{s}" for s in Q2_SUBJECTS]
    t["tau_tb"] = t[tau_cols].mean(axis=1)
    mask = t.oracle == ""
    t.loc[mask, "rank"] = t.loc[mask, "tau_tb"].rank(ascending=False, method="min")
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subjects", nargs="+", default=SUBJECTS)
    ap.add_argument("--suites", type=int, default=100)
    ap.add_argument("-k", type=int, default=25)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=str(Path(__file__).parent / "outputs" / "tv3"))
    a = ap.parse_args()
    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    all_rows, all_extras = [], {}
    for sid in a.subjects:
        try:
            rows, extras = run_subject(sid, a.suites, a.k, a.seed, out_dir)
        except Exception as e:
            print(f"[{sid}] FAILED: {type(e).__name__}: {e}", flush=True)
            all_rows += [{"subject": sid, "metric": m, "oracle": m in ORACLE, "status": "Thieu", "note": f"subject: {e}"}
                         for m in TV3_METRICS]
            continue
        all_rows += rows
        all_extras[sid] = extras

    df = pd.DataFrame(all_rows)
    df.drop(columns=["all_meta_metrics"], errors="ignore").to_csv(out_dir / "q2_per_subject.csv", index=False)
    if "all_meta_metrics" in df:
        df[["subject", "metric", "all_meta_metrics"]].to_csv(out_dir / "all_meta_metrics.csv", index=False)
    q1 = df.pivot(index="metric", columns="subject", values="status").reindex(TV3_METRICS)
    q1.to_csv(out_dir / "bang5_status.csv")
    build_table9(df).to_csv(out_dir / "bang9_tv3.csv", index=False)
    print("\n=== Bang 5 (status)\n", q1.to_string())
    print("\n=== Bang 9\n", build_table9(df).round(3).to_string(index=False))
    print(f"\nwritten to {out_dir}")


if __name__ == "__main__":
    main()
