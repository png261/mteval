"""Merge the kill_repeat.py shards of one program into a stability report.

A cell is unstable when its verdict string (pipeline verdict + R re-runs on the same machine) holds more than one
letter. Outputs per program:
  * how many cells were re-run, how many are unstable, in how many mutants / fault versions; the original program
    ("orig", built like the fault versions, the pipeline's control) is reported apart from the fault versions;
  * checks that the raw pipeline records and the package agree (same kills, crashes and timeouts for every mutant);
  * how much of the difference with the Zenodo package the unstable cells explain;
  * "stable kills" (killed in every run) and the mutation score (MS) of the 10 original suites of every MR computed
    with all pipeline kills vs stable kills only (max difference, Kendall tau_b between the two rankings);
  * per mutant / version, the unstable cells as package pair ids with their verdict strings.
usage: stability_merge.py STAB_DIR RAW_DIR NEW_PKG REF_PKG OUT_JSON
stability_merge3.py = ../../2026-11-28_kill_stability/scripts/stability_merge.py, plus SKIP_MUTANTS (env, comma-separated):
mutants that were not re-run on purpose (print_tokens m45: ~5 h per pass). They are listed in units.skipped_mutants, have
no unstable cell by construction and keep their pipeline kills as "stable" kills."""
import json
import os
import sys
from collections import Counter

from scipy.stats import kendalltau

STAB, RAW, NEW, REF, OUT = sys.argv[1:6]
SKIP = {int(x) for x in os.environ.get("SKIP_MUTANTS", "").split(",") if x}


def jl(p):
    return json.load(open(p))


units = [json.loads(x) for f in sorted(os.listdir(STAB)) if f.endswith(".jsonl") for x in open(os.path.join(STAB, f))]
assert len(units) == len({(u["u"], u["id"]) for u in units}), "a unit was written twice"
pk = jl(f"{NEW}/pairs.json")
pid = {p["name"]: p["id"] for p in pk}
valid = {int(k) for k, v in jl(f"{NEW}/clean.json").items() if v["status"] == "pass"}
ref_m = {m["mid"]: m for m in jl(f"{REF}/mutants_all.json")}
new_m = {m["mid"]: m for m in jl(f"{NEW}/mutants_all.json")}
mu = [u for u in units if u["u"] == "m"]
fu = [u for u in units if u["u"] == "f" and u["id"] != "orig"]
orig = [u for u in units if u["u"] == "f" and u["id"] == "orig"]
assert not {int(u["id"]) for u in mu} & SKIP, "a skipped mutant was re-run"
assert {int(u["id"]) for u in mu} | SKIP == set(new_m), "the re-run did not cover every mutant of the package"
res = {"units": {"mutants": len(mu), "mutants_expected": len(new_m), "skipped_mutants": sorted(SKIP),
                 "fault_versions": len(fu), "orig_control": len(orig)}}


def part(us):
    rerun = sum(u["cells"] - u["timeout_not_rerun"] for u in us)
    uns = sum(len(u["unstable"]) for u in us)
    pat = Counter("".join(sorted(set(s))) for u in us for s in u["unstable"].values())
    return {"cells": sum(u["cells"] for u in us), "cells_rerun": rerun,
            "timeout_cells_not_rerun": sum(u["timeout_not_rerun"] for u in us),
            "unstable_cells": uns, "unstable_share": round(uns / rerun, 6) if rerun else None,
            "units_with_unstable": sum(1 for u in us if u["unstable"]), "letters_in_unstable_cells": dict(pat.most_common())}


res["mutants"] = part(mu)
res["faults"] = part(fu)
res["orig_control"] = part(orig)

# the raw pipeline records (what was re-run) must be the records the package was packed from
raw = {k: jl(f"{RAW}/mutants/{k}.json") for k in new_m}


def same(k, raw_key, pkg_key):
    return {pid[x] for x in raw[k][raw_key]} == set(new_m[k][pkg_key])


res["checks"] = {"mutants_raw_equals_package": sum(1 for k in new_m if same(k, "killed", "kills") and same(k, "crashed", "crashes")
                                                   and same(k, "timedout", "timedout")),
                 "mutants_aborted_after_timeouts": sorted(k for k in new_m if raw[k].get("aborted_after_timeouts"))}

# stable kills per mutant (package ids)
U = {int(u["id"]): {pid[k]: s for k, s in u["unstable"].items()} for u in mu}
stable, anyk = {}, {}
for k, m in new_m.items():
    un = U.get(k, {})
    stable[k] = set(m["kills"]) - set(un)
    anyk[k] = set(m["kills"]) | {i for i, s in un.items() if "K" in s}
res["mutant_status"] = {"killed_pipeline": sum(1 for m in new_m.values() if m["kills"]),
                        "killed_stable": sum(1 for k in new_m if stable[k]),
                        "killed_in_some_run": sum(1 for k in new_m if anyk[k]),
                        "status_depends_on_unstable_cells": sorted(k for k in new_m if bool(stable[k]) != bool(anyk[k]))}


# difference with the Zenodo package explained by unstable cells (mutants not aborted in either run)
def st(m, i):
    return "K" if i in set(m["kills"]) else "C" if i in set(m["crashes"]) else "T" if i in set(m["timedout"]) else "S"


diff = expl = 0
for k, a in ref_m.items():
    b = new_m[k]
    if a.get("aborted_after_timeouts") or raw[k].get("aborted_after_timeouts"):
        continue
    for name in raw[k]["reached"]:
        i = pid[name]
        if st(a, i) != st(b, i):
            diff += 1
            expl += i in U.get(k, {})
res["vs_zenodo"] = {"differing_cells": diff, "flagged_unstable": expl, "share_flagged": round(expl / diff, 4) if diff else None}

# MS of the original suites (suite 1-10 of every MR) with all kills vs stable kills
suites = sorted({(p["mr"], p["suite"]) for p in pk if p.get("suite", 0) > 0})
members = {s: {p["id"] for p in pk if (p["mr"], p.get("suite")) == s and p["id"] in valid} for s in suites}
n = len(new_m)
ms_all = [sum(1 for k in new_m if set(new_m[k]["kills"]) & members[s]) / n for s in suites]
ms_st = [sum(1 for k in new_m if stable[k] & members[s]) / n for s in suites]
tau = kendalltau(ms_all, ms_st).statistic if len(set(ms_all)) > 1 and len(set(ms_st)) > 1 else None
res["suite_ms"] = {"suites": len(suites), "max_abs_diff": round(max(abs(a - b) for a, b in zip(ms_all, ms_st)), 4),
                   "mean_abs_diff": round(sum(abs(a - b) for a, b in zip(ms_all, ms_st)) / len(suites), 4),
                   "kendall_tau_b_all_vs_stable": round(tau, 4) if tau is not None else None}

# fault versions whose detection depends on unstable cells.  kill_repeat.py re-ran every valid pair of a version, which
# is only right when the pipeline did too, i.e. when no version was stopped after MAX_TO timeouts
fs = {}
for u in fu + orig:
    rec = jl(f"{RAW}/faults/{u['id']}.json")
    assert not rec.get("aborted_after_timeouts"), f"fault version {u['id']} was stopped after MAX_TO timeouts"
    kills = {pid[x] for x in rec["killed"]}
    un = {pid[x]: s for x, s in u["unstable"].items()}
    fs[u["id"]] = {"kills": len(kills), "unstable": len(un), "detected_stable": bool(kills - set(un)),
                   "detected_some_run": bool(kills | {i for i, s in un.items() if "K" in s})}
versions = [v for v in fs if v != "orig"]
res["faults"]["detected_pipeline"] = sorted(v for v in versions if fs[v]["kills"])
res["fault_detection_depends_on_unstable"] = sorted(v for v in versions if fs[v]["detected_stable"] != fs[v]["detected_some_run"])
res["orig_control"]["kills_pipeline"] = fs["orig"]["kills"] if orig else None
res["per_mutant_unstable"] = {str(k): v for k, v in sorted(U.items()) if v}
res["per_fault_unstable"] = {u["id"]: {pid[x]: s for x, s in u["unstable"].items()} for u in fu + orig if u["unstable"]}
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if not k.startswith("per_")}, indent=1))
