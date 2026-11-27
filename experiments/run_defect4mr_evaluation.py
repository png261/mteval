"""Evaluate MTEval's kill-matrix metrics on the Defect4MR mutation study.

Defect4MR (Zenodo 10.5281/zenodo.21203424, v1.0.1) ships, for 30+ real-defect cases, the verdict of every
metamorphic-relation driver on every mutant (`data/mutation/results.jsonl`) and, per case, which MR groups
detect the *real* defect on the buggy arm (`data/mutation/REALDEFECT-FACE.md`). This script treats

    case            -> a subject
    MR driver       -> a test (one column of the kill matrix)
    MR group        -> a suite:  T1 (pattern MR), B1 / B2 (literature / random baselines), A1 (ablations of T1)

computes the MTEval metrics that need only a kill matrix for every (case, group) suite, and asks the
meta-evaluation question: does the metric's score predict whether the suite detects the real defect?

Coverage-based metrics (MC, k-MR, C_*, ED_*, ...) cannot be evaluated here: the archive has no per-test coverage.

    python experiments/run_defect4mr_evaluation.py --download           # fetch + verify the archive
    python experiments/run_defect4mr_evaluation.py --data DIR           # DIR = .../P12-Defect4MR-1.0.1
"""

import argparse
import hashlib
import json
import re
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mteval.core.subject import minimal_mask_from_kills  # noqa: E402
from mteval.meta_metrics import evaluate_all, max_attainable_tau  # noqa: E402
from mteval.metrics import get_metric  # noqa: E402

RECORD = "21203937"  # Zenodo version record of v1.0.1 (the DOI 10.5281/zenodo.21203424 is the concept record)
ARCHIVE = "P12-Defect4MR-1.0.1.zip"
MD5 = "c8fe0b296441f3ceb94e5696c5fcd608"
METRICS = ["MS_mt", "MS_mt_crash", "MS_mt_rel", "MS_mt_min", "MR_FDR", "MR_FDR_mr", "FDR_pair", "MR_div"]
GROUPS = ["T1", "B1", "B2", "A1"]


def download(dest: Path) -> Path:
    """Download the archive into an empty directory, verify its MD5 and unpack it. Returns the data directory."""
    dest.mkdir(parents=True, exist_ok=True)
    if any(dest.iterdir()):
        raise SystemExit(f"{dest} is not empty; pass an empty directory")
    zpath = dest / ARCHIVE
    urllib.request.urlretrieve(f"https://zenodo.org/api/records/{RECORD}/files/{ARCHIVE}/content", zpath)
    md5 = hashlib.md5(zpath.read_bytes()).hexdigest()
    if md5 != MD5:
        raise SystemExit(f"checksum mismatch: {md5} != {MD5}")
    with zipfile.ZipFile(zpath) as z:
        z.extractall(dest)
    return dest / ARCHIVE[:-4]


def load_matrices(results_jsonl: Path):
    """case -> telemetry dict (kill / crash matrices over valid mutants x MR drivers) and group -> driver columns."""
    rows = [json.loads(line) for line in results_jsonl.read_text().splitlines() if line.strip()]
    cases = {}
    for r in rows:
        cases.setdefault(r["case"], []).append(r)
    out = {}
    for case, rs in cases.items():
        drivers = sorted({r["mr_id"] for r in rs if r["mr_id"]}, key=lambda m: (m.split("-")[0], m))
        col = {m: i for i, m in enumerate(drivers)}
        group_of = {r["mr_id"]: r["group"] for r in rs if r["mr_id"] and r["group"]}
        mutants = sorted({r["mutant_id"] for r in rs})
        row = {m: i for i, m in enumerate(mutants)}
        kill = np.zeros((len(mutants), len(drivers)), bool)
        crash = np.zeros_like(kill)
        valid = np.ones(len(mutants), bool)
        for r in rs:
            i = row[r["mutant_id"]]
            if r["verdict"] == "nocompile":
                valid[i] = False
                continue
            why = r.get("why") or ""
            j = col[r["mr_id"]]
            if r["verdict"] == "kill":
                (crash if why.startswith(("crash", "timeout")) else kill)[i, j] = True
        tele = {"kill_matrix": kill, "crash_matrix": crash, "mutant_valid": valid,
                "mr_ids": np.array(drivers), "mutant_ids": np.array(mutants)}
        tele["minimal_mask"] = minimal_mask_from_kills(kill | crash, valid)
        suites = {g: np.array([col[m] for m in drivers if group_of.get(m) == g]) for g in GROUPS}
        out[case.lower()] = (tele, suites)
    return out


def load_real_defect_face(face_md: Path):
    """case -> {group: fraction of the group's relations that detect the real defect on the buggy arm}."""
    face = {}
    for line in face_md.read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or not re.match(r"^[a-f]-[a-z0-9]+-\d+$", cells[0]):
            continue
        frac = lambda s: int(s.split("/")[0]) / int(s.split("/")[1])
        retain = lambda s: 1.0 if s.startswith("RETAIN") else 0.0
        face[cells[0]] = {"T1": 1.0 if cells[1].startswith("DETECT") else 0.0, "B1": frac(cells[2]), "B2": frac(cells[3]),
                          "A1": (retain(cells[4]) + retain(cells[5])) / 2}
    return face


def load_package(root: Path):
    """Read the MTEval package layout (defect4mr_scientific.tar.gz, one directory per case with pairs.json,
    mutants/*.json and realbugs.json). Returns the same (mats, face) as the Defect4MR-archive loaders.

    Only the 34 verified cases ship mutants and a per-relation real-defect label (reproduced_by_mr); the rest are skipped.
    The package records which pairs killed a mutant but not how (no crash/timeout split), so the crash matrix is empty
    and MS_mt_crash equals MS_mt.
    """
    mats, face = {}, {}
    for case_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        real = json.loads((case_dir / "realbugs.json").read_text())
        mutants = sorted(m for m in (case_dir / "mutants").glob("*.json") if not m.name.startswith("._") and m.name != "manifest.json")  # AppleDouble files; manifest.json only repeats the per-mutant files
        if "reproduced_by_mr" not in real or not mutants:
            continue
        pairs = json.loads((case_dir / "pairs.json").read_text())["pairs"]
        drivers = sorted({p["mr_id"] for p in pairs}, key=lambda m: (m.split("-")[0], m))
        col = {m: i for i, m in enumerate(drivers)}
        group_of = {p["mr_id"]: p["group"] for p in pairs}
        rows = [json.loads(m.read_text(errors="replace")) for m in mutants]  # a few 'note' fields hold raw non-UTF-8 source bytes
        kill = np.zeros((len(rows), len(drivers)), bool)
        for i, r in enumerate(rows):
            for pid in r["killed_by_pairs"]:
                kill[i, col[pid]] = True
        valid = np.ones(len(rows), bool)
        tele = {"kill_matrix": kill, "crash_matrix": np.zeros_like(kill), "mutant_valid": valid,
                "mr_ids": np.array(drivers), "mutant_ids": np.array([r["mutant_id"] for r in rows])}
        tele["minimal_mask"] = minimal_mask_from_kills(kill, valid)
        suites = {g: np.array([col[m] for m in drivers if group_of[m] == g]) for g in GROUPS}
        case = case_dir.name.lower()
        mats[case] = (tele, suites)
        hit = real["reproduced_by_mr"]
        face[case] = {g: float(np.mean([hit[m] > 0 for m in drivers if group_of[m] == g])) for g in GROUPS if len(suites[g])}
    return mats, face


def bootstrap_tau_ci(scores, truth, case_idx, n_boot=2000, seed=0):
    """95% CI of Kendall tau, resampling whole cases (the units of one case are not independent)."""
    rng = np.random.default_rng(seed)
    ids = np.unique(case_idx)
    members = {c: np.flatnonzero(case_idx == c) for c in ids}
    taus = []
    for _ in range(n_boot):
        pick = np.concatenate([members[c] for c in rng.choice(ids, len(ids))])
        s, t = scores[pick], truth[pick]
        if np.ptp(s) > 0 and np.ptp(t) > 0:
            taus.append(stats.kendalltau(s, t).statistic)
    return (float(np.percentile(taus, 2.5)), float(np.percentile(taus, 97.5))) if taus else (float("nan"),) * 2


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, help="unpacked Defect4MR directory (contains data/mutation)")
    ap.add_argument("--tarball", type=Path, help="defect4mr_scientific.tar.gz (MTEval package layout) instead of the v1.0.1 archive")
    ap.add_argument("--download", type=Path, nargs="?", const=ROOT / ".cache" / "defect4mr",
                    help="download and verify v1.0.1 into this empty directory first")
    ap.add_argument("--out", type=Path, default=ROOT / "experiments" / "outputs" / "defect4mr_evaluation.md")
    a = ap.parse_args()
    if a.tarball:
        md5 = hashlib.md5(a.tarball.read_bytes()).hexdigest()
        import tempfile
        with tempfile.TemporaryDirectory() as tmp, tarfile.open(a.tarball) as t:
            t.extractall(tmp, filter="data")
            mats, face = load_package(Path(tmp) / "mteval_dataset")
        source = f"defect4mr_scientific.tar.gz (md5 {md5})"
    else:
        data = download(a.download) if a.download else a.data
        if data is None:
            ap.error("pass --data DIR, --download or --tarball FILE")
        mats = load_matrices(data / "data" / "mutation" / "results.jsonl")
        face = load_real_defect_face(data / "data" / "mutation" / "REALDEFECT-FACE.md")
        source = f"Defect4MR v1.0.1 (md5 {MD5})"
    cases = sorted(c for c in face if c in mats)

    units = []  # (case_idx, group, n_mrs, truth, {metric: score})
    for ci, case in enumerate(cases):
        tele, suites = mats[case]
        for g in GROUPS:
            idx = suites[g]
            if len(idx) == 0:
                continue
            scores = {m: float(get_metric(m).compute(idx, tele)) for m in METRICS}
            units.append((ci, g, len(idx), face[case][g], scores))
    case_idx = np.array([u[0] for u in units]); grp = np.array([u[1] for u in units])
    size = np.array([u[2] for u in units], float); truth = np.array([u[3] for u in units])

    lines = ["# Defect4MR evaluation of MTEval's kill-matrix metrics", "",
             f"Archive: {source}. Cases: {len(cases)} with both a mutation matrix and a real-defect face; "
             f"suites: {len(units)} (case x MR group). Mutants per case: "
             f"{int(np.median([mats[c][0]['kill_matrix'].shape[0] for c in cases]))} (median).", "",
             ("Truth = fraction of the suite's relations that reproduce the *real* defect on the buggy arm (`reproduced_by_mr` in each case's realbugs.json). "
              "Score = the metric computed from the mutant kill matrix. The package does not record crash/timeout kills, so MS_mt_crash equals MS_mt and MR_FDR_mr equals MR_FDR. "
              if a.tarball else
              "Truth = fraction of the suite's relations that detect the *real* defect on the buggy arm "
              "(T1: DETECT=1; B1/B2: x/3; A1: mean of the two ablations RETAIN). Score = the metric computed from the mutant kill matrix."), "",
             "## Mean score and real-defect detection per MR group", "",
             "| Group | MRs per suite | MS_mt | MS_mt_crash | MR_FDR | Real-defect detection |", "|---|---|---|---|---|---|"]
    for g in GROUPS:
        m = grp == g
        if not m.any():
            continue
        mean = lambda k: np.nanmean([u[4][k] for u, keep in zip(units, m) if keep])
        lines.append(f"| {g} | {size[m].mean():.1f} | {mean('MS_mt'):.3f} | {mean('MS_mt_crash'):.3f} | {mean('MR_FDR'):.3f} | {truth[m].mean():.3f} |")

    lines += ["", "## Does the metric predict real-defect detection?", "",
              f"Kendall tau-b over all {len(units)} suites (95% CI: bootstrap over cases). 'tau | size' is the Kendall partial correlation "
              "controlling for the number of relations in the suite (T1 has 1, B1/B2 3, A1 2). "
              f"Ceiling: ties in the truth cap tau-b at {max_attainable_tau(truth):.3f}.", "",
              "| Metric | NaN suites | tau | 95% CI | tau given size | Spearman | rank-biserial |", "|---|---|---|---|---|---|---|"]
    for k in METRICS:
        s = np.array([u[4][k] for u in units])
        ok = np.isfinite(s)
        if ok.sum() < 5 or np.ptp(s[ok]) == 0:
            lines.append(f"| {k} | {int((~ok).sum())} | n/a (constant or too few) | | | | |")
            continue
        res = evaluate_all(s[ok], truth[ok], size[ok], names=["kendall_tau", "partial_kendall", "spearman_rho", "rank_biserial"])
        lo, hi = bootstrap_tau_ci(s[ok], truth[ok], case_idx[ok])
        lines.append(f"| {k} | {int((~ok).sum())} | {res['kendall_tau']:.3f} | [{lo:.3f}, {hi:.3f}] | {res['partial_kendall']:.3f} | "
                     f"{res['spearman_rho']:.3f} | {res['rank_biserial']:.3f} |")
    lines += ["", "## Reading this", "",
              "- Defect4MR's own conclusion (its README, 'two constructs') is that mutant kill rate and real-defect detection are different "
              "things; this table measures how far apart they are for MTEval's metrics.",
              f"- Units from the same case are not independent, hence the case-level bootstrap; with {len(cases)} cases the intervals are wide.",
              "- T1 detects the real defect in every case (a ceiling), so most of the signal is between groups, which is what the size "
              "control checks."]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
