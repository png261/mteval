"""Tinh lai doc lap MS_mt_rel_strict va MS_mt_min, so voi scores_main_k100.csv.gz. Chi doc du lieu.

  python -I recompute_ms.py <thu muc experiments/full_v1> <thu muc chua cac goi du lieu da giai nen>

Chi dung ma cua kho de sinh lai suite (make_suites.build); phan cham MS duoc viet lai o day.
"""
import csv
import glob
import gzip
import json
import os
import sys

import numpy as np

EXCLUDED_MRS = {"z3": {"sae"}}
ALIAS = {"print_tokens": "printtokens", "print_tokens2": "printtokens2"}
INVALID = {"nocompile", "invalid", "error", "compile_error", "build_fail", "build_failed",
           "tce_equivalent", "equivalent", "skipped"}
COLS = ("MS_mt_rel_strict", "MS_mt_min")


def find_package(root, name):
    for n in (name, ALIAS.get(name, name)):
        hits = glob.glob(os.path.join(root, n, "mteval_*"))
        if hits:
            return hits[0]
    return None


def load_kills(pkg, name):
    """Moi mutant hop le -> tap cap bi giet 'strict' (vi pham MR, khong crash/timeout)."""
    pairs = json.load(open(f"{pkg}/pairs.json", encoding="utf-8"))
    clean = json.load(open(f"{pkg}/clean.json", encoding="utf-8"))
    usable = {int(p["id"]) for p in pairs
              if clean.get(str(p["id"]), {}).get("status") == "pass"
              and str(p["mr"]) not in EXCLUDED_MRS.get(name, set())}
    kills, disagree = [], 0
    for path in sorted(glob.glob(f"{pkg}/mutants/*.json")):
        r = json.load(open(path, encoding="utf-8"))
        if str(r.get("status", "")).lower() in INVALID:
            continue
        by_list = ({int(x) for x in r.get("kills") or []} - {int(x) for x in r.get("crashes") or []}
                   - {int(x) for x in r.get("timedout") or []})
        if r.get("cell_status") is not None:
            by_cell = {int(p) for p, s in r["cell_status"].items() if s == "violated"}
            disagree += by_cell != by_list
            by_list = by_cell
        kills.append(frozenset(by_list & usable))
    return kills, disagree


def minimal_set(kills):
    """Mutant toi thieu dong (Ammann 2014): giu 1 dai dien cho moi tap giet khong chua tap giet nao khac."""
    distinct = sorted({s for s in kills if s}, key=len)
    minimal = []
    for s in distinct:
        if not any(m < s for m in minimal):
            minimal.append(s)
    return minimal


def main(full_v1, data_root):
    sys.path.insert(0, full_v1)
    import common
    import make_suites

    with gzip.open(os.path.join(full_v1, "results", "scores_main_k100.csv.gz"), "rt") as f:
        published = {}
        for r in csv.DictReader(f):
            published[(r["subject"], int(r["seed"]), int(r["suite_id"]))] = r

    for name in common.SUBJECTS:
        pkg = find_package(data_root, name)
        if pkg is None:
            print(f"{name}: CHUA CO goi du lieu")
            continue
        common.subject_dir = lambda _n, p=pkg: __import__("pathlib").Path(p)
        kills, disagree = load_kills(pkg, name)
        killable = [s for s in kills if s]
        minimal = minimal_set(kills)
        rows, _ = make_suites.build(name, common.SEEDS, common.KS, common.N_SUITES)
        m_max = max(r["m"] for r in rows)

        def score(idx):
            suite = set(idx)
            return (sum(1 for s in killable if s & suite) / len(killable),
                    sum(1 for s in minimal if s & suite) / len(minimal))

        worst, n, mrs_bad = [0.0, 0.0], 0, 0
        for r in rows:
            if r["k"] != 100 or r["m"] != m_max:
                continue
            p = published[(name, r["seed"], r["suite_id"])]
            mrs_bad += p["mrs"] != "+".join(r["mrs"])
            for i, v in enumerate(score(r["idx"])):
                worst[i] = max(worst[i], abs(v - float(p[COLS[i]])))
            n += 1
        ok = n == 300 and max(worst) < 1e-9 and not mrs_bad
        shipped = os.path.exists(f"{pkg}/mutant_subsumption.json")
        print(f"{name}: {'KHOP' if ok else 'LECH'} dong={n} m={m_max} lech_max_strict={worst[0]:.2e} "
              f"lech_max_min={worst[1]:.2e} mrs_khac={mrs_bad} | mutant_hop_le={len(kills)} "
              f"giet_duoc={len(killable)} toi_thieu={len(minimal)} cell_status_lech_list={disagree} "
              f"co_file_subsumption={shipped}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
