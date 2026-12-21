"""SQLite: which mutants does CODDTest (Zhang & Rigger, SIGMOD 2025) kill that the six released MRs (NoREC, TLP x5) do not?

Both kill runs use the same 2,000 sampled Mull mutants (released sample, seed 2026) and the same harness (mc-validity
mull_km.py, fork-server mode, T_SIDE 600 s). Only valid pairs count (clean.json status "pass"). The CODDTest run stops a
mutant after 50 timed-out pairs (aborted_after_timeouts; the SIR tier's rule), the released run does not.

    python experiments/run_sqlite_codd_kills.py --old <released kit dir> --new <CODDTest kit dir> [--out DIR]
(each dir: pairs.json, clean.json, sample.json, mutants/<k>.json)
Output: experiments/outputs/sqlite_codd/kills.json, kills.md"""

import argparse
import collections
import json
from pathlib import Path


def load(d: Path):
    pairs = json.load(open(d / "pairs.json"))
    clean = json.load(open(d / "clean.json"))
    valid = {int(p["id"]) for p in pairs if clean.get(str(p["id"]), {}).get("status") == "pass"}
    mr = {int(p["id"]): p["mr"] for p in pairs}
    smp = json.load(open(d / "sample.json"))["sample"]
    recs = {}
    for m in smp:
        f = d / "mutants" / f"{m['k']}.json"
        if f.exists():
            recs[m["k"]] = json.load(open(f))
    return {"valid": valid, "mr": mr, "sample": smp, "recs": recs, "n_pairs": len(pairs)}


def killed_by(x, k, strict=False):
    r = x["recs"].get(k)
    if r is None:
        return set()
    bad = set(r.get("crashed", [])) | set(r.get("timedout", [])) if strict else set()
    return {int(p) for p in r.get("killed", []) if int(p) in x["valid"] and int(p) not in bad}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", type=Path, required=True)
    ap.add_argument("--new", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "outputs" / "sqlite_codd")
    a = ap.parse_args()
    old, new = load(a.old), load(a.new)
    assert [m["id"] for m in old["sample"]] == [m["id"] for m in new["sample"]], "different mutant samples"
    ks = [m["k"] for m in old["sample"]]
    res = {"mutants": len(ks), "pairs_old": len(old["valid"]), "pairs_new": len(new["valid"]),
           "covered_old": sum(m["covered"] for m in old["sample"]), "covered_new": sum(m["covered"] for m in new["sample"]),
           "new_records": len(new["recs"]), "new_missing": [m["k"] for m in new["sample"] if m["covered"] and m["k"] not in new["recs"]],
           "new_aborted": sorted(k for k, r in new["recs"].items() if r.get("aborted_after_timeouts")),
           "new_prefix_timeout": sorted(k for k, r in new["recs"].items() if r.get("prefix_timeout"))}
    for strict in (False, True):
        ko = {k for k in ks if killed_by(old, k, strict)}
        kn = {k for k in ks if killed_by(new, k, strict)}
        per_mr = collections.Counter()
        for k in ks:
            for mr in {old["mr"][p] for p in killed_by(old, k, strict)}:
                per_mr[mr] += 1
        res["strict" if strict else "all"] = {
            "killed_old": len(ko), "killed_new": len(kn), "both": len(ko & kn), "new_only": len(kn - ko),
            "old_only": len(ko - kn), "union": len(ko | kn), "killed_per_old_mr": dict(per_mr),
            "new_only_ids": sorted(kn - ko)}
    a.out.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(a.out / "kills.json", "w"), indent=1)
    md = ["# SQLite: six released MRs vs CODDTest", "",
          f"Mutants {res['mutants']} (covered: released pool {res['covered_old']}, CODDTest {res['covered_new']}); "
          f"valid pairs: released {res['pairs_old']}, CODDTest {res['pairs_new']}.",
          f"CODDTest records {res['new_records']}; aborted after 50 timeouts {len(res['new_aborted'])} "
          f"(prefix timeout {len(res['new_prefix_timeout'])}); covered but not run {len(res['new_missing'])}.", "",
          "| Kills | released MRs | CODDTest | both | CODDTest only | released only | union |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for key, name in (("all", "all kill cells"), ("strict", "without crash/timeout cells")):
        r = res[key]
        md.append(f"| {name} | {r['killed_old']} | {r['killed_new']} | {r['both']} | {r['new_only']} | {r['old_only']} | {r['union']} |")
    md += ["", "Released MRs, mutants killed per MR: " + ", ".join(f"{m} {n}" for m, n in sorted(res["all"]["killed_per_old_mr"].items()))]
    (a.out / "kills.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
