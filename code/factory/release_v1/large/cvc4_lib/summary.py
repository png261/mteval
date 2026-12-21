"""CVC4 with libcvc4.so mutants (rq2/data/cvc4_lib): kills restricted to valid pairs, as pack_release.py does.
Valid pairs = the released cvc4 package's clean.json (status pass; cov_empty already marked)."""
import collections, glob, json, os
H = os.path.expanduser("~")
D = f"{H}/mc-validity/rq2/data/cvc4_lib"
clean = json.load(open(f"{H}/chi/mteval_release/out_schema_v1/mteval_cvc4_v1/clean.json"))
valid = {int(k) for k, v in clean.items() if v["status"] == "pass"}
pairs = {p["id"]: p for p in json.load(open(f"{D}/pairs.json"))}
smp = json.load(open(f"{D}/sample.json"))
N = len(smp["sample"])
recs = [json.load(open(f)) for f in glob.glob(f"{D}/mutants/*.json")]
raw = sum(1 for r in recs if r["killed"])
kv = {r["k"]: sorted(set(r["killed"]) & valid) for r in recs}
killed = {k for k, v in kv.items() if v}
inv_only = sum(1 for r in recs if r["killed"] and not kv[r["k"]])
crash_v = sum(1 for r in recs if set(r["crashed"]) & valid)
to_v = sum(1 for r in recs if set(r["timedout"]) & valid)
kill_and_crash = sum(1 for r in recs if kv[r["k"]] and set(kv[r["k"]]) & set(r["crashed"]))
cells = sum(len(v) for v in kv.values())
suites = collections.defaultdict(set)
for k, v in kv.items():
    for pid in v:
        suites[(pairs[pid]["mr"], pairs[pid]["suite"])].add(k)
allsu = sorted({(p["mr"], p["suite"]) for p in pairs.values()})
by_mr = collections.defaultdict(list)
for s in allsu:
    by_mr[s[0]].append(len(suites[s]))
ms = [len(suites[s]) / N for s in allsu]
by_mr_kill = collections.Counter()
for k, v in kv.items():
    for mr in {pairs[p]["mr"] for p in v}:
        by_mr_kill[mr] += 1
print(json.dumps({
    "population": smp["n_all"], "sample": N, "covered": sum(m["covered"] for m in smp["sample"]), "ran": len(recs),
    "valid_pairs": len(valid), "pairs": len(pairs),
    "killed_raw": raw, "killed_valid": len(killed), "killed_only_on_invalid": inv_only,
    "kill_cells_valid": cells, "mutants_kill_and_crash_same_pair": kill_and_crash,
    "mutants_with_crash_on_valid": crash_v, "mutants_with_timeout_on_valid": to_v,
    "ms_suite_min_max_pct": [round(100 * min(ms), 2), round(100 * max(ms), 2)],
    "ms_mr_pct": {mr: round(100 * by_mr_kill[mr] / N, 2) for mr in sorted(by_mr)},
    "killed_per_suite_by_mr": {mr: v for mr, v in sorted(by_mr.items())},
    "distinct_ms_min_over_mr": min(len(set(v)) for v in by_mr.values()),
    "suites_per_mr": {mr: len(v) for mr, v in by_mr.items()},
}, indent=1))
