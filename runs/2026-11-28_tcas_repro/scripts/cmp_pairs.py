"""Compare generated tcas pairs (gen_tcas_xie.py output) with a reference pairs.json. usage: cmp_pairs.py REF CAND..."""
import json, sys
ref = json.load(open(sys.argv[1]))
R = {p["id"]: p for p in ref}
for c in sys.argv[2:]:
    cand = json.load(open(c))
    C = {p["id"]: p for p in cand}
    same_order = [p["id"] for p in ref] == [p["id"] for p in cand]
    only_r, only_c = sorted(set(R) - set(C)), sorted(set(C) - set(R))
    diff = {}
    for k in set(R) & set(C):
        for f in set(R[k]) | set(C[k]):
            if R[k].get(f) != C[k].get(f):
                diff.setdefault(f, []).append(k)
    print(json.dumps({"cand": c, "n_ref": len(ref), "n_cand": len(cand), "identical_file": ref == cand, "same_order": same_order,
                      "only_ref": only_r[:5] + (["..."] if len(only_r) > 5 else []), "n_only_ref": len(only_r),
                      "only_cand": only_c[:5], "n_only_cand": len(only_c),
                      "diff_fields": {f: {"n": len(v), "ex": sorted(v)[:4]} for f, v in diff.items()}}))
