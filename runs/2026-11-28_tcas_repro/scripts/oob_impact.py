"""Impact of tcas pairs whose input reads Positive_RA_Alt_Thresh[Alt_Layer_Value] out of bounds (ALV outside 0..3)."""
import glob, json, os, sys
D = sys.argv[1]
pairs = json.load(open(D + "/pairs.json")); clean = json.load(open(D + "/clean.json"))
valid = {int(k) for k, v in clean.items() if v["status"] == "pass"}
oob = {p["id"] for p in pairs if any(not 0 <= int(p[s]["argv"][6]) <= 3 for s in "ab")}
oob_valid = oob & valid
ms = json.load(open(D + "/mutants_all.json"))
res = {"oob_pairs": len(oob), "oob_valid_pairs": len(oob_valid), "oob_invalid_pairs": sorted(oob - valid),
       "kill_cells": sum(len(m["kills"]) for m in ms), "kill_cells_on_oob_valid": sum(len(set(m["kills"]) & oob_valid) for m in ms),
       "mutants_killed": sum(1 for m in ms if m["kills"]),
       "mutants_killed_by_some_oob": sorted(m["mid"] for m in ms if set(m["kills"]) & oob_valid),
       "mutants_killed_only_by_oob": sorted(m["mid"] for m in ms if m["kills"] and set(m["kills"]) <= oob_valid)}
fk = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(D + "/faults/v*.json")}
res["faults_detected_only_by_oob"] = sorted((v for v, r in fk.items() if r["kills"] and set(r["kills"]) <= oob_valid), key=lambda x: int(x[1:]))
res["faults_with_some_oob_kills"] = sum(1 for r in fk.values() if set(r["kills"]) & oob_valid)
per_mr = {}
for p in pairs:
    if p["id"] in oob_valid:
        per_mr[p["mr"]] = per_mr.get(p["mr"], 0) + 1
res["oob_valid_per_mr"] = per_mr
res["oob_valid_in_suites_1_10"] = sum(1 for p in pairs if p["id"] in oob_valid and p.get("suite", 0) > 0)
print(json.dumps(res, indent=1))
