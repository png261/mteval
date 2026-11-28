"""Collect the numbers of the tcas rebuild into one JSON (read by the README and the Word report)."""
import glob, json, os, re, sys
R = sys.argv[1]; L1 = f"{R}/L1/sir_build/out/tcas_xie"; REF = f"{R}/ref/checkA/mteval_tcas_v1"; NEW = f"{R}/pkg/L1b/final/mteval_tcas_v1"
jl = lambda p: json.load(open(p))
s = {}
s["gen_stats"] = jl(f"{L1}/gen_stats.json")
cl = jl(f"{L1}/clean.json"); s["clean"] = {k: sum(1 for v in cl.values() if v["status"] == k) for k in sorted({v["status"] for v in cl.values()})}
s["invalid_pairs"] = sorted(k for k, v in cl.items() if v["status"] != "pass")
ms = [jl(f) for f in glob.glob(f"{L1}/mutants/*.json")]
s["mutants"] = {"n": len(ms), "killed": sum(bool(m["killed"]) for m in ms), "reached": sum(bool(m["reached"]) for m in ms),
                "crashed_any": sum(bool(m["crashed"]) for m in ms), "timedout_any": sum(bool(m["timedout"]) for m in ms),
                "kill_cells": sum(len(m["killed"]) for m in ms), "cxx_default": len(jl(f"{L1}/mutants_cxx_default.json"))}
fs = {os.path.basename(f)[:-5]: jl(f) for f in glob.glob(f"{L1}/faults/*.json")}
fv = {k: v for k, v in fs.items() if k != "orig"}
s["faults"] = {"versions": len(fv), "built": sum(v["built"] for v in fv.values()), "detected": sum(bool(v["killed"]) for v in fv.values()),
               "undetected": sorted((k for k, v in fv.items() if not v["killed"]), key=lambda x: int(x[1:])),
               "orig_control_kills": len(fs["orig"]["killed"])}
em = jl(f"{NEW}/expected_metrics.json"); s["expected_metrics_rows"] = len(em["rows"])
meta = jl(f"{REF}/subject_meta.json")
s["ref_meta"] = {k: meta.get(k) for k in ("package_version", "counts", "runtime", "kill_stability", "seeded_faults")}
for name in ("cmp_ref_vs_L1", "cmp_ref_vs_L1b", "cmp_L1_vs_L2"):
    c = jl(f"{R}/logs/{name}.json"); s[name] = {"files": {k: (v if isinstance(v, int) else len(v)) for k, v in c["files"].items()},
                                                 "byte_different": c["files"]["byte_different"][:6], "verdict": c["verdict"]}
log = open(f"{R}/logs/L1_pipeline.log").read()
s["log_marks"] = re.findall(r"^(\S+ ?\S*) (start L1.*?cpu=\d+|pairs: \d+|built|mutants \d+|cov done|clean Counter.*|kill done|run_tcas.sh done.*|faults done|DONE L1)$", log, re.M)
json.dump(s, open(f"{R}/logs/summary.json", "w"), indent=1)
print(json.dumps(s, indent=1)[:4000])
