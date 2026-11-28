"""Numbers of one SIR rebuild, read from the result files, for the README and the Word report.
Same as ../../2026-11-28_totinfo_replace_repro/scripts/summarize_sir.py, with the level folder as a parameter.
usage: summarize_sir3.py R LV PROG [TAG]   -> R/logs/summary_PROG[TAG].json   (reference package R/ref/checkA_PROG)
TAG names a second run of the same program (schedule2 in L3b: TAG=_r100); it is also the suffix of its cmp/kill_diff files."""
import glob
import json
import os
import re
import sys

R, LV, P = sys.argv[1:4]
TAG = sys.argv[4] if len(sys.argv) > 4 else ""
RAW = f"{R}/{LV}/sir_build/pairs/{P}_xie"
REF = f"{R}/ref/checkA_{P}/mteval_{P}_v1"


def jl(p):
    return json.load(open(p))


s = {"program": P, "level": LV, "tag": TAG, "gen_stats": jl(f"{RAW}/gen_stats.json")}
cl = jl(f"{RAW}/clean.json")
s["clean"] = {k: sum(1 for v in cl.values() if v["status"] == k) for k in sorted({v["status"] for v in cl.values()})}
ms = {int(os.path.basename(f)[:-5]): jl(f) for f in glob.glob(f"{RAW}/mutants/*.json")}
s["mutants"] = {"n": len(ms), "killed": sum(bool(m["killed"]) for m in ms.values()), "reached": sum(bool(m["reached"]) for m in ms.values()),
                "crashed_any": sum(bool(m["crashed"]) for m in ms.values()), "timedout_any": sum(bool(m["timedout"]) for m in ms.values()),
                "aborted_after_timeouts": sum(bool(m.get("aborted_after_timeouts")) for m in ms.values()),
                "kill_cells": sum(len(m["killed"]) for m in ms.values())}
fs = {os.path.basename(f)[:-5]: jl(f) for f in glob.glob(f"{RAW}/faults/*.json")}
fv = {k: v for k, v in fs.items() if k != "orig"}
s["faults"] = {"versions": len(fv), "built": sum(v["built"] for v in fv.values()), "detected": sum(bool(v["killed"]) for v in fv.values()),
               "undetected": sorted((k for k, v in fv.items() if not v["killed"]), key=lambda x: int(x[1:])),
               "orig_control_kills": len(fs["orig"]["killed"]) if "orig" in fs else None}
if os.path.isdir(REF):
    meta = jl(f"{REF}/subject_meta.json")
    s["ref"] = {k: meta.get(k) for k in ("package_version", "counts", "kill_stability")}
    s["ref"]["seeded_faults"] = {k: v for k, v in meta.get("seeded_faults", {}).items() if k != "what"}
for name in ("cmp_ref_vs", "kill_diff"):
    p = f"{R}/logs/{name}_{P}{TAG}.json"
    if os.path.exists(p):
        c = jl(p)
        s[name] = ({"files": {k: (v if isinstance(v, int) else len(v)) for k, v in c["files"].items()}, "verdict": c["verdict"],
                    "content_keys": sorted(c["content"])} if name.startswith("cmp") else
                   {k: c[k] for k in ("mutants", "same_kill_data", "aborted_same", "killed_ref", "killed_new")} | {"n_differ": len(c["differ"])})
log = open(f"{R}/logs/{LV}_{P}_pipeline.log").read()
s["log_marks"] = re.findall(rf"^(\S+ ?\S*) (start {LV} .*|pairs: \d+|\w+ done|DONE {LV} \w+|clean Counter.*)$", log, re.M)
json.dump(s, open(f"{R}/logs/summary_{P}{TAG}.json", "w"), indent=1)
print(json.dumps(s, indent=1)[:3000])
