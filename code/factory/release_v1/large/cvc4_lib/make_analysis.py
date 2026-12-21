"""Analysis data set of CVC4 with libcvc4.so mutants (29/11/2026), the input of pack_release.py cvc4.
Coverage, pairs and baseline do not depend on the mutants, so they are the files of rq2/data/analysis_cvc4 (symlinks;
kit pairs.json and clean.json of cvc4 and cvc4_lib are byte-identical). Mutant records follow faithful_data.py exactly.
usage: make_analysis.py OUT"""
import json, os, sys
H = os.path.expanduser("~")
D = f"{H}/mc-validity/rq2/data"
SRC, MULL, OUT = f"{D}/analysis_cvc4", f"{D}/cvc4_lib", sys.argv[1]
assert not os.path.exists(OUT), OUT
os.makedirs(f"{OUT}/mutants")
for f in ("clean.json", "elements.npz", "elements_meta.json", "pairs.json"):
    os.symlink(f"{SRC}/{f}", f"{OUT}/{f}")
smp = json.load(open(f"{MULL}/sample.json"))
n = 0
for m in smp["sample"]:
    f = f"{MULL}/mutants/{m['k']}.json"
    r = json.load(open(f)) if os.path.exists(f) else None
    assert not (m["covered"] and r is None), f"covered mutant k{m['k']} not run"
    rec = {"mid": m["k"], "id": m["id"], "op": m["op"], "file": m["file"], "line": m["line"],
           "elem": f"{m['file']}:{m['line']}", "status": "ok",
           "kills": sorted(r["killed"]) if r else [], "crashes": sorted(r["crashed"]) if r else [],
           "timedout": sorted(r["timedout"]) if r else [], "reached": len(r["reached"]) if r else 0,
           "t": r.get("t", {}) if r else {}}
    json.dump(rec, open(f"{OUT}/mutants/m{m['k']}.json", "w"))
    n += 1
json.dump({"population": smp["n_all"], "exported": n}, open(f"{OUT}/mull_population.json", "w"))
print("mutants exported", n, "of population", smp["n_all"])
