"""Mutant-level filter: drop the mutants with an unstable cell (stability_<prog>.json), then the mutants with a timeout in
either package (timeouts depend on machine speed and were not re-run), and check that every remaining mutant has the
same kill row, crashes, timeouts and abort flag in the rebuilt package as in the Zenodo package.
usage: mutant_filter.py STABILITY_JSON NEW_PKG REF_PKG OUT_JSON"""
import json
import sys


def jl(p):
    return json.load(open(p))


STABF, NEW, REF, OUT = sys.argv[1:5]
unstable = {int(k) for k in jl(STABF)["per_mutant_unstable"]}
ref_m = {m["mid"]: m for m in jl(f"{REF}/mutants_all.json")}
new_m = {m["mid"]: m for m in jl(f"{NEW}/mutants_all.json")}
assert set(ref_m) == set(new_m)


def row(m):
    return (frozenset(m["kills"]), frozenset(m["crashes"]), frozenset(m["timedout"]), bool(m.get("aborted_after_timeouts")))


same = {k for k in new_m if row(new_m[k]) == row(ref_m[k])}
timeout = {k for k in new_m if new_m[k]["timedout"] or ref_m[k]["timedout"] or new_m[k].get("aborted_after_timeouts")
           or ref_m[k].get("aborted_after_timeouts")}
groups = {"unstable": sorted(unstable), "timeout_not_unstable": sorted(timeout - unstable),
          "rest": sorted(set(new_m) - unstable - timeout)}
res = {"mutants": len(new_m), "identical_to_zenodo": len(same)}
for g, ks in groups.items():
    res[g] = {"mutants": len(ks), "identical_to_zenodo": sum(1 for k in ks if k in same),
              "killed_rebuilt": sum(1 for k in ks if new_m[k]["kills"]), "killed_zenodo": sum(1 for k in ks if ref_m[k]["kills"]),
              "differing": [k for k in ks if k not in same], "ids": ks}
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps({g: ({k: v for k, v in x.items() if k != "ids"} if isinstance(x, dict) else x) for g, x in res.items()}))
