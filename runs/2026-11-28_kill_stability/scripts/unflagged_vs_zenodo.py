"""Cells that differ from the Zenodo package although all 5 runs on intekcom agree (not flagged unstable): how many per
mutant and per transition (Zenodo verdict -> verdict here).  Same cell set as stability_merge.py's vs_zenodo (mutants
not stopped after MAX_TO timeouts in either run, cells the pipeline reached).
usage: unflagged_vs_zenodo.py STABILITY_JSON RAW_DIR NEW_PKG REF_PKG OUT_JSON"""
import json
import sys
from collections import Counter


def jl(p):
    return json.load(open(p))


STABF, RAW, NEW, REF, OUT = sys.argv[1:6]
stab = jl(STABF)
pid = {p["name"]: p["id"] for p in jl(f"{NEW}/pairs.json")}
ref_m = {m["mid"]: m for m in jl(f"{REF}/mutants_all.json")}
new_m = {m["mid"]: m for m in jl(f"{NEW}/mutants_all.json")}
U = {int(k): {int(i) for i in v} for k, v in stab["per_mutant_unstable"].items()}


def st(m, i):
    return "K" if i in set(m["kills"]) else "C" if i in set(m["crashes"]) else "T" if i in set(m["timedout"]) else "S"


trans_flagged, trans_unflagged, per_mutant = Counter(), Counter(), {}
for k, a in ref_m.items():
    b = new_m[k]
    raw = jl(f"{RAW}/mutants/{k}.json")
    if a.get("aborted_after_timeouts") or raw.get("aborted_after_timeouts"):
        continue
    flagged = unflagged = 0
    for name in raw["reached"]:
        i = pid[name]
        x, y = st(a, i), st(b, i)
        if x == y:
            continue
        if i in U.get(k, set()):
            trans_flagged[f"{x}->{y}"] += 1
            flagged += 1
        else:
            trans_unflagged[f"{x}->{y}"] += 1
            unflagged += 1
    if flagged or unflagged:
        per_mutant[k] = {"differing": flagged + unflagged, "flagged_unstable": flagged, "not_flagged": unflagged,
                         "has_unstable_cells": k in U}
nf = [m for m in per_mutant.values() if m["not_flagged"]]
res = {"differing_cells": sum(trans_flagged.values()) + sum(trans_unflagged.values()),
       "not_flagged_cells": sum(trans_unflagged.values()),
       "transitions_flagged": dict(trans_flagged.most_common()), "transitions_not_flagged": dict(trans_unflagged.most_common()),
       "mutants_differing": len(per_mutant), "mutants_with_not_flagged_cells": len(nf),
       "not_flagged_cells_in_mutants_with_unstable_cells": sum(m["not_flagged"] for m in nf if m["has_unstable_cells"]),
       "mutants_differing_without_any_unstable_cell": sorted(k for k, m in per_mutant.items() if not m["has_unstable_cells"]),
       "per_mutant": {str(k): v for k, v in sorted(per_mutant.items(), key=lambda kv: -kv[1]["differing"])}}
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "per_mutant"}, indent=1))
for k, v in list(res["per_mutant"].items())[:15]:
    print(k, v)
