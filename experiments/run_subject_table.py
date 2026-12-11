#!/usr/bin/env python3
"""Subject table of the paper (Table tab:subjects, Section III-A), computed from unpacked MTEval v1 packages.

Per package: size tier, category, version, executable lines (gcov line universe, elements_meta.json n_line),
number of MRs, test pairs (valid), mutants run, killed mutants in the strict kill matrix
(kill cells that are also crash or timeout cells removed, as in the loader's kill_matrix_strict).

Category is not stored in the packages; it is set in CATEGORY below (team proposal, see paper TODO).

Usage (from code/):
  python experiments/run_subject_table.py <dir>/mteval_{sqlite,duckdb,replace,totinfo,tcas}_v1
Output: experiments/outputs/table_subjects.{md,json,tex}
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"

# (category, language) per subject: proposal of team 1, to be agreed before submission.
CATEGORY = {
    "sqlite": ("DBMS", "C"),
    "duckdb": ("DBMS", "C++"),
    "replace": ("Xử lý chuỗi", "C"),
    "totinfo": ("Số/thống kê", "C"),
    "tcas": ("Logic điều khiển", "C"),
}
TIER_VI = {"large": "Lớn", "medium": "Trung bình", "small": "Nhỏ"}
TIER_ORDER = {"large": 0, "medium": 1, "small": 2}


def row(path: str) -> dict:
    j = lambda n: json.load(open(os.path.join(path, n)))  # noqa: E731
    meta = j("subject_meta.json")
    sid = meta.get("subject") or os.path.basename(path.rstrip("/"))
    pop = j("population.json")
    muts = j("mutants_all.json")
    muts = muts if isinstance(muts, list) else muts["mutants"]
    valid = {int(k) for k, v in j("clean.json").items() if v.get("status") == "pass"}
    run = pop.get("run_set", {})
    run_ids = set(run["mids"]) if isinstance(run, dict) and "mids" in run else {m["mid"] for m in muts}
    ms = [m for m in muts if m["mid"] in run_ids]
    killed_raw = killed_strict = 0
    for m in ms:
        k = {p for p in (m.get("kills") or []) if p in valid}
        killed_raw += bool(k)
        # crash cells include timeouts, as in Subject.telemetry["kill_matrix_strict"]
        crash = set(m.get("crashes") or []) | set(m.get("timeouts") or []) | set(m.get("timedout") or [])
        killed_strict += bool(k - crash)
    cat, lang = CATEGORY.get(sid, ("?", "?"))
    return {
        "subject": sid,
        "name": meta["system"]["name"],
        "version": meta["system"]["version"],
        "release": meta.get("release"),
        "tier": meta.get("tier"),
        "category": cat,
        "language": lang,
        "exec_lines": j("elements_meta.json")["n_line"],
        "mrs": len(meta.get("mrs") or []),
        "pairs": meta.get("pairs"),
        "valid_pairs": len(valid),
        "population": pop.get("population"),
        "mutants_run": len(ms),
        "killed_raw": killed_raw,
        "killed_strict": killed_strict,
    }


def vn(n: int) -> str:
    """Vietnamese thousands separator (dot)."""
    return f"{n:,}".replace(",", ".")


def tex_escape(s: str) -> str:
    return s.replace("_", r"\_")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("packages", nargs="+")
    a = ap.parse_args()
    rows = sorted((row(p) for p in a.packages), key=lambda r: TIER_ORDER.get(r["tier"], 9))  # stable: keeps argument order within a tier
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    json.dump(rows, open(OUTPUT_DIR / "table_subjects.json", "w"), indent=1, ensure_ascii=False)

    md = ["# Subject table (paper tab:subjects), from the MTEval v1 packages", "",
          "| Tier | Subject | Version | Category | Exec. lines | MRs | Pairs (valid) | Mutants run (population) | Killed raw | Killed strict |",
          "|:---|:---|:---|:---|---:|---:|---:|---:|---:|---:|"]
    tex, prev = [], None
    for r in rows:
        md.append(f"| {r['tier']} | {r['name']} | {r['version']} | {r['category']} ({r['language']}) | {r['exec_lines']:,} | {r['mrs']} | "
                  f"{r['pairs']:,} ({r['valid_pairs']:,}) | {r['mutants_run']:,} ({r['population']:,}) | {r['killed_raw']} | {r['killed_strict']} |")
        if prev is not None and r["tier"] != prev:
            tex.append(r"    \midrule")
        tier = TIER_VI.get(r["tier"], r["tier"]) if r["tier"] != prev else ""
        tex.append(f"    {tier} & {tex_escape(r['name'])} & {r['category']} ({r['language']}) & {vn(r['exec_lines'])} & {r['mrs']} & "
                   f"{vn(r['valid_pairs'])} & {vn(r['mutants_run'])} & {r['killed_strict']} \\\\")
        prev = r["tier"]
    md += ["", "Exec. lines: executable lines measured by gcov (gcovr) on the version used; DuckDB counts src/ only, SQLite sqlite3.c + shell.c.",
           "Killed strict: at least one kill cell that is not also a crash or timeout cell."]
    (OUTPUT_DIR / "table_subjects.md").write_text("\n".join(md) + "\n")
    (OUTPUT_DIR / "table_subjects.tex").write_text("\n".join(tex) + "\n")
    print("\n".join(md))
    print("\n".join(tex))


if __name__ == "__main__":
    main()
