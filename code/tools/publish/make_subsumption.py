#!/usr/bin/env python3
"""Write mutant_subsumption.json, the minimal mutant set of a package, which Subject reads instead of recomputing it
(DATASET_TODO_v2 item 6).

usage: python tools/publish/make_subsumption.py PACKAGE_DIR [OUT_FILE] [--exclude-mr MR ...]
       (default OUT_FILE: PACKAGE_DIR/mutant_subsumption.json; Z3: --exclude-mr sae, as the paper's ground truth)

Dynamic minimal set (Ammann et al., ICST 2014), the rule of mteval.core.subject.minimal_mask_from_kills: among the valid
killed mutants, one representative (lowest mid) per kill set that has no strict subset among the other kill sets.
Two sets, both over valid pairs only (the packages store kills on valid pairs):
  minimal_mutants         from the raw kill lists (`kills`, crash cells included), what Subject computes today, so
                          MS_mt_min does not change when the file ships;
  minimal_mutants_strict  from strict kills (kills minus crashes minus timedout) without the pairs of --exclude-mr
                          MRs, the ground truth of the paper (Z3 drops SAE pairs: 37 of 96 killed).
Which one MS_mt_min should use is a group decision (DATASET_TODO_v2 milestone M0, decision b).
Standard library only, so it runs on the build server next to the packages.
"""
import argparse
import glob
import json
import os

INVALID = {"nocompile", "invalid", "error", "compile_error", "build_fail", "build_failed", "tce_equivalent", "equivalent",
           "skipped"}  # = mteval.core.subject.INVALID_MUTANT_STATUSES


def minimal(kill_sets):
    """kill_sets: [(mid, mutant id, frozenset of pair ids)] in mid order -> ids of the minimal set."""
    first = {}
    for _, mid_id, s in kill_sets:
        if s:
            first.setdefault(s, mid_id)
    sets = list(first)
    return sorted((first[s] for s in sets if not any(o < s for o in sets)), key=str)


def main(pkg, out, exclude_mrs=()):
    drop = {p["id"] for p in json.load(open(os.path.join(pkg, "pairs.json"))) if p.get("mr") in exclude_mrs}
    recs = sorted((json.load(open(f)) for f in glob.glob(os.path.join(pkg, "mutants", "*.json"))),
                  key=lambda r: r.get("mid", 0))
    if not recs:
        recs = json.load(open(os.path.join(pkg, "mutants_all.json")))
    ok = [r for r in recs if str(r.get("status", "")).lower() not in INVALID]
    raw = [(r.get("mid"), r["id"], frozenset(r.get("kills") or [])) for r in ok]
    strict = [(r.get("mid"), r["id"], frozenset(set(r.get("kills") or []) - set(r.get("crashes") or [])
                                                - set(r.get("timedout") or []) - drop)) for r in ok]
    doc = {
        "rule": "dynamic minimal set (Ammann et al., ICST 2014): one mutant (lowest mid) per kill set with no strict subset",
        "pairs": "valid pairs only",
        "strict_excluded_mrs": sorted(exclude_mrs),
        "minimal_mutants": minimal(raw),
        "minimal_mutants_strict": minimal(strict),
        "killed": sum(1 for _, _, s in raw if s),
        "killed_strict": sum(1 for _, _, s in strict if s),
        "equivalent_mutants": "not filtered (equivalent is null in every record)",
    }
    json.dump(doc, open(out, "w"), indent=1)
    print(f"{pkg}: minimal {len(doc['minimal_mutants'])}/{doc['killed']} raw, "
          f"{len(doc['minimal_mutants_strict'])}/{doc['killed_strict']} strict -> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pkg")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--exclude-mr", nargs="*", default=[])
    a = ap.parse_args()
    main(a.pkg, a.out or os.path.join(a.pkg, "mutant_subsumption.json"), set(a.exclude_mr))
