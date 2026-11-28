"""Cell-level agreement of a rebuilt SIR kill matrix with the reference package. A cell = (mutant, valid pair that
reaches the mutant's line); verdict killed / crash / timeout / survived. Mutants aborted after MAX_TO timeouts in
either run are counted apart (the aborted run did not see every pair).
usage: cell_agreement.py RAW_DIR REF_PKG  -> JSON on stdout"""
import json, os, sys
from collections import Counter
RAW, REF = sys.argv[1], sys.argv[2]
idx = {p["id"]: i for i, p in enumerate(json.load(open(f"{RAW}/pairs.json")))}
ref = {m["mid"]: m for m in json.load(open(f"{REF}/mutants_all.json"))}
cells = agree = 0; trans = Counter(); aborted = []; status_same = 0; n = 0
for f in os.listdir(f"{RAW}/mutants"):
    k = int(f.split(".")[0]); r = json.load(open(f"{RAW}/mutants/{f}")); m = ref[k]; n += 1
    status_same += bool(r["killed"]) == bool(m["kills"])
    if r.get("aborted_after_timeouts") or m.get("aborted_after_timeouts"):
        aborted.append(k); continue
    ks, cs, ts = set(m["kills"]), set(m["crashes"]), set(m["timedout"])
    ok, oc, ot = ({idx[x] for x in r[key]} for key in ("killed", "crashed", "timedout"))
    for pid in r["reached"]:
        i = idx[pid]
        a = "killed" if i in ks else "crash" if i in cs else "timeout" if i in ts else "survived"
        b = "killed" if i in ok else "crash" if i in oc else "timeout" if i in ot else "survived"
        cells += 1; agree += a == b
        if a != b:
            trans[f"{a}->{b}"] += 1
print(json.dumps({"mutants": n, "killed_status_same": status_same, "aborted_in_either": len(aborted), "aborted_list": sorted(aborted),
                  "cells": cells, "cells_agree": agree, "agreement": round(agree / cells, 4) if cells else None,
                  "transitions_ref_to_new": dict(trans.most_common())}, indent=1))
