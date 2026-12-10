"""Read-only audit of the downloaded v1 packages, compared with Team 1's summary table.

For every subject it reports what the package itself says (subject_meta.json) and what the data
files contain (pairs, clean.json, mutants_all.json, mutants/, population, faults, realbugs), counts
"killed" in several ways (so we can see which definition gives Team 1's numbers), and searches every
JSON file for Team 1's values (e.g. 960) to find where they could come from.

  python audit_dataset.py                  # uses MTEVAL_DATA_DIR (default /home/intekcom/mteval_1/data_duc)
Writes dataset_audit.md and dataset_audit.json next to this script. Modifies nothing.
"""

from __future__ import annotations

import collections
import hashlib
import json
import os
import sys
from pathlib import Path

DATA = Path(os.environ.get("MTEVAL_DATA_DIR", "/home/intekcom/mteval_1/data_duc")) / "subjects"
OUT = Path(__file__).resolve().parent

# Team 1's table: subject -> (mutants, killed, pairs, size MB of the .tar.gz)
TEAM1 = {
    "sqlite": (19328, 960, 6000, 761.3), "duckdb": (14328, 940, 6000, 753.7), "z3": (6628, 125, 3000, 595.5),
    "grep": (2986, 368, 3000, 23.0), "tcas": (87, 49, 4089, 0.8), "schedule": (83, 49, 6033, 4.9),
    "schedule2": (124, 42, 6176, 5.4), "print_tokens": (158, 72, 6673, 5.2), "print_tokens2": (157, 64, 6651, 6.0),
    "replace": (303, 121, 3007, 3.8), "totinfo": (221, 89, 1463, 1.4),
}


def load(p: Path):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def as_list(x):
    return list(x.values()) if isinstance(x, dict) else list(x or [])


def dir_mb(d: Path) -> float:
    return sum(f.stat().st_size for f in d.rglob("*") if f.is_file()) / 1e6


def verify_manifest(d: Path):
    m = d / "MANIFEST.sha256"
    if not m.exists():
        return "no MANIFEST"
    bad = total = 0
    for line in m.read_text().splitlines():
        parts = line.split(maxsplit=1)
        if len(parts) != 2:
            continue
        total += 1
        h, name = parts[0], parts[1].lstrip("*").strip()
        f = d / name
        if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != h:
            bad += 1
    return f"{total - bad}/{total} files OK"


def find_values(d: Path, targets: set, max_mb=60):
    """(file, json path, value) for every number equal to one of targets in the package's JSON files."""
    hits = []

    def walk(x, path, fname):
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, f"{path}.{k}", fname)
        elif isinstance(x, list):
            if len(x) in targets:
                hits.append((fname, path + " (list length)", len(x)))
            for i, v in enumerate(x[:50000]):
                walk(v, f"{path}[{i}]", fname)
        elif isinstance(x, (int, float)) and not isinstance(x, bool) and x in targets:
            hits.append((fname, path, x))

    for f in sorted(d.glob("*.json")):
        if f.stat().st_size / 1e6 <= max_mb:
            try:
                walk(load(f), "", f.name)
            except Exception:
                pass
    return hits


def audit(name: str) -> dict:
    d = DATA / name
    r = {"subject": name, "dir": str(d), "size_mb_extracted": round(dir_mb(d), 1), "manifest": verify_manifest(d)}
    meta = load(d / "subject_meta.json")
    r["meta_keys"] = sorted(meta)
    for k in ("counts", "mutants", "ground_truth", "invalid_pairs", "kill_stability", "kill_verification",
              "package_version", "release", "deviations", "limitations"):
        if k in meta:
            r[f"meta.{k}"] = meta[k]

    pairs = load(d / "pairs.json")
    clean = load(d / "clean.json")
    status = collections.Counter(clean.get(str(p["id"]), {}).get("status", "missing") for p in pairs)
    valid = {int(p["id"]) for p in pairs if clean.get(str(p["id"]), {}).get("status") == "pass"}
    r["pairs"] = len(pairs)
    r["pairs_valid"] = len(valid)
    r["pair_status"] = dict(status)
    r["pairs_per_mr"] = dict(collections.Counter(p["mr"] for p in pairs))

    muts = as_list(load(d / "mutants_all.json"))
    r["mutants_all"] = len(muts)
    r["mutant_status"] = dict(collections.Counter(str(m.get("status")) for m in muts))
    r["mutant_equivalent"] = sum(1 for m in muts if m.get("equivalent"))
    r["mutant_reached"] = sum(1 for m in muts if m.get("reached"))

    def s(m, key):
        return {int(x) for x in (m.get(key) or [])}

    kills = [s(m, "kills") for m in muts]
    crashes = [s(m, "crashes") for m in muts]
    touts = [s(m, "timedout") for m in muts]
    r["killed_any"] = sum(1 for k in kills if k)
    r["killed_valid_pairs"] = sum(1 for k in kills if k & valid)
    r["killed_strict"] = sum(1 for k, c, t in zip(kills, crashes, touts) if (k - c - t) & valid)
    r["killed_or_crashed"] = sum(1 for k, c in zip(kills, crashes) if k | c)
    r["killed_or_crashed_or_timeout"] = sum(1 for k, c, t in zip(kills, crashes, touts) if k | c | t)
    r["crashed_any"] = sum(1 for c in crashes if c)
    r["kill_cells"] = sum(len(k) for k in kills)
    r["crash_cells"] = sum(len(c) for c in crashes)
    r["status_killed"] = sum(1 for m in muts if str(m.get("status")).lower() in ("killed", "kill"))

    mdir = d / "mutants"
    if mdir.is_dir():
        files = list(mdir.glob("*.json"))
        r["mutants_dir_files"] = len(files)
        k_files = 0
        for f in files:
            try:
                x = load(f)
                if x.get("kills") or x.get("killing_tests"):
                    k_files += 1
            except Exception:
                pass
        r["mutants_dir_killed"] = k_files

    pop = load(d / "population.json")
    r["population_keys"] = sorted(pop) if isinstance(pop, dict) else type(pop).__name__
    pv = pop.get("population") if isinstance(pop, dict) else pop
    r["population"] = pv if isinstance(pv, int) else (len(pv) if hasattr(pv, "__len__") else pv)
    for extra in ("mull_population.json", "population_full.json"):
        if (d / extra).exists():
            x = load(d / extra)
            r[extra] = len(as_list(x)) if not isinstance(x, int) else x

    fdir = d / "faults"
    if fdir.is_dir():
        fs = [load(f) for f in sorted(fdir.glob("*.json")) if f.stem != "orig"]
        r["faults"] = len(fs)
        r["faults_built"] = sum(1 for x in fs if x.get("built", True))
        r["faults_detected_any_pair"] = sum(1 for x in fs if x.get("kills"))
        r["faults_detected_valid_strict"] = sum(
            1 for x in fs if (set(map(int, x.get("kills") or [])) - set(map(int, x.get("crashes") or []))
                              - set(map(int, x.get("timedout") or []))) & valid)
    if (d / "realbugs.json").exists():
        rb = load(d / "realbugs.json")
        items = as_list(rb)
        r["realbugs"] = len(items)
        r["realbugs_status"] = dict(collections.Counter(str(x.get("status")) for x in items if isinstance(x, dict)))
        r["realbugs_detected"] = sum(1 for x in items if isinstance(x, dict) and x.get("detect"))

    if name in TEAM1:
        tm, tk, tp, tmb = TEAM1[name]
        r["team1"] = {"mutants": tm, "killed": tk, "pairs": tp, "tar_gz_mb": tmb}
        cands = {k: v for k, v in r.items() if isinstance(v, int)}
        r["team1_killed_matches"] = [k for k, v in cands.items() if v == tk]
        r["team1_mutants_matches"] = [k for k, v in cands.items() if v == tm]
        r["team1_values_found_in_json"] = [f"{f}{p} = {v}" for f, p, v in find_values(d, {tk, tm})][:40]
    return r


def main():
    subjects = [s for s in TEAM1 if (DATA / s).is_dir()] + sorted(
        x.name for x in DATA.iterdir() if x.is_dir() and x.name not in TEAM1)
    if not subjects:
        sys.exit(f"no subjects under {DATA}")
    res = []
    for s in subjects:
        print(f"[audit] {s} ...", flush=True)
        res.append(audit(s))
    json.dump(res, open(OUT / "dataset_audit.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)

    L = ["# Dataset audit (read-only) vs Team 1 table", "", f"Data: `{DATA}`", "",
         "## 1. Side by side", "",
         "| subject | pairs (T1 / pkg) | valid | mutants T1 | mutants_all | population | killed T1 | killed_any | "
         "killed (valid pairs) | killed strict | killed or crashed | meta killed_after | match? |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        t = r.get("team1", {})
        gt = r.get("meta.ground_truth", {}) if isinstance(r.get("meta.ground_truth"), dict) else {}
        ok_m = t.get("mutants") in (r["mutants_all"], r["population"])
        ok_k = t.get("killed") in (r["killed_any"], r["killed_valid_pairs"])
        L.append(f"| {r['subject']} | {t.get('pairs', '—')} / {r['pairs']} | {r['pairs_valid']} | {t.get('mutants', '—')} | "
                 f"{r['mutants_all']} | {r['population']} | {t.get('killed', '—')} | {r['killed_any']} | "
                 f"{r['killed_valid_pairs']} | {r['killed_strict']} | {r['killed_or_crashed']} | "
                 f"{gt.get('killed_after', '—')} | {'✓' if ok_m and ok_k and t.get('pairs') == r['pairs'] else '✗'} |")
    L += ["", "## 2. Where could Team 1's numbers come from?", ""]
    for r in res:
        if r.get("team1") and not (r["team1"]["killed"] in (r["killed_any"], r["killed_valid_pairs"])
                                   and r["team1"]["mutants"] in (r["mutants_all"], r["population"])):
            L += [f"### {r['subject']}", "",
                  f"- Team 1: mutants {r['team1']['mutants']}, killed {r['team1']['killed']}",
                  f"- package counts equal to Team 1 killed: {r['team1_killed_matches'] or 'none'}",
                  f"- package counts equal to Team 1 mutants: {r['team1_mutants_matches'] or 'none'}",
                  f"- Team 1 values found in package JSON: {r['team1_values_found_in_json'] or 'none'}",
                  f"- other counts: kill_cells {r['kill_cells']}, crash_cells {r['crash_cells']}, crashed_any "
                  f"{r['crashed_any']}, killed_or_crashed_or_timeout {r['killed_or_crashed_or_timeout']}, "
                  f"status=killed {r['status_killed']}, mutants/ files {r.get('mutants_dir_files', '—')} "
                  f"(with kills {r.get('mutants_dir_killed', '—')})",
                  "- subject_meta.json says:", "", "```json",
                  json.dumps({k[5:]: r[k] for k in r if k.startswith("meta.") and k[5:] in
                              ("mutants", "ground_truth", "counts", "kill_verification", "kill_stability")},
                             ensure_ascii=False, indent=1, default=str)[:3000], "```", ""]
    L += ["## 3. Per-subject details", ""]
    for r in res:
        L += [f"### {r['subject']}", "",
              f"- manifest: {r['manifest']}; extracted size {r['size_mb_extracted']} MB"
              + (f" (Team 1 .tar.gz {r['team1']['tar_gz_mb']} MB)" if r.get("team1") else ""),
              f"- pair status: {r['pair_status']}; pairs per MR: {r['pairs_per_mr']}",
              f"- mutant status: {r['mutant_status']}; equivalent {r['mutant_equivalent']}; reached {r['mutant_reached']}",
              f"- faults: {r.get('faults', 0)} (built {r.get('faults_built', '—')}, detected {r.get('faults_detected_any_pair', '—')},"
              f" detected strictly by a valid pair {r.get('faults_detected_valid_strict', '—')})"
              + (f"; realbugs {r['realbugs']} {r['realbugs_status']}, with detecting pairs {r['realbugs_detected']}"
                 if "realbugs" in r else ""),
              ""]
    (OUT / "dataset_audit.md").write_text("\n".join(L), encoding="utf-8")
    print(f"[audit] wrote {OUT / 'dataset_audit.md'} and dataset_audit.json")


if __name__ == "__main__":
    main()
