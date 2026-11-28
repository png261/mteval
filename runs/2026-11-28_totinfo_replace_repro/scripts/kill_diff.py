"""Kill data of a rebuilt SIR package vs the reference, mutant by mutant, plus aborted_after_timeouts taken from the
raw pipeline records (the 1.1.0 package does not carry it).  usage: kill_diff.py REF_PKG NEW_PKG RAW_PAIRS_DIR"""
import json, os, sys
REF, NEW, RAW = sys.argv[1:4]
jl = lambda p: json.load(open(p))
ra = {m["mid"]: m for m in jl(f"{REF}/mutants_all.json")}
rb = {m["mid"]: m for m in jl(f"{NEW}/mutants_all.json")}
raw = {int(f[:-5]): jl(f"{RAW}/mutants/{f}") for f in os.listdir(f"{RAW}/mutants")}
res = {"mutants": len(ra), "same_kill_data": 0, "differ": {}, "aborted_ref": sorted(k for k, m in ra.items() if m.get("aborted_after_timeouts")),
       "aborted_new": sorted(k for k, r in raw.items() if r.get("aborted_after_timeouts"))}
for k in sorted(ra):
    a, b = ra[k], rb[k]
    d = {f: {"ref": len(a[f]) if isinstance(a[f], list) else a[f], "new": len(b[f]) if isinstance(b[f], list) else b[f],
             "only_ref": sorted(set(a[f]) - set(b[f]))[:5] if isinstance(a[f], list) else None,
             "only_new": sorted(set(b[f]) - set(a[f]))[:5] if isinstance(a[f], list) else None}
         for f in ("kills", "crashes", "timedout", "reached") if a[f] != b[f]}
    if d:
        res["differ"][k] = {"op": a["op"], "line": a["line"], "aborted_ref": a.get("aborted_after_timeouts"),
                            "aborted_new": bool(raw[k].get("aborted_after_timeouts")), **d}
    else:
        res["same_kill_data"] += 1
res["aborted_same"] = res["aborted_ref"] == res["aborted_new"]
res["killed_ref"] = sum(1 for m in ra.values() if m["kills"]); res["killed_new"] = sum(1 for m in rb.values() if m["kills"])
print(json.dumps(res, indent=1))
