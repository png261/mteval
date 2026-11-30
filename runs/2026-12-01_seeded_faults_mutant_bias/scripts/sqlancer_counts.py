#!/usr/bin/env python3
"""Counts of the public SQLancer bug list (github.com/sqlancer/bugs, bugs.json) for SQLite and DuckDB: entries,
status, oracle of the fixed bugs, year, and fixed logic bugs (oracle PQS, NoREC or TLP*) with a fix link.
The file is untrusted downloaded data: it is only parsed with json.load (run with python3 -I).
Usage: sqlancer_counts.py BUGS_JSON OUT_JSON"""
import collections
import json
import re
import sys

b = json.load(open(sys.argv[1], encoding="utf-8"))


def year(d):
    m = re.search(r"(\d{4})", d or "")
    return m.group(1) if m else "?"


out = {"_total_entries": len(b), "_by_dbms": dict(collections.Counter(x.get("dbms") for x in b))}
for name in ("SQLite", "DuckDB"):
    xs = [x for x in b if (x.get("dbms") or "").lower() == name.lower()]
    fixed = [x for x in xs if x.get("status") == "fixed"]
    logic = [x for x in fixed if (x.get("oracle") or "") in ("PQS", "NoREC") or (x.get("oracle") or "").startswith("TLP")]
    with_fix = [x for x in logic if any(k.startswith("fix") or k == "commit" for k in (x.get("links") or {}))]
    out[name] = {"entries": len(xs), "status": dict(collections.Counter(x.get("status") for x in xs)),
                 "fixed": len(fixed), "oracle_fixed": dict(collections.Counter(x.get("oracle") for x in fixed)),
                 "fixed_by_year": dict(sorted(collections.Counter(year(x.get("date")) for x in fixed).items())),
                 "fixed_logic": len(logic), "fixed_logic_with_fix_link": len(with_fix)}
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), indent=1)
print(json.dumps({k: (v if k.startswith("_") else {kk: v[kk] for kk in ("entries", "fixed", "fixed_logic")}) for k, v in out.items()}))
