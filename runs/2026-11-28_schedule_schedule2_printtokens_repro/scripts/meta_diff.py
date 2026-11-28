"""Differences between the subject_meta.json of two packages (reference vs rebuilt), field by field.
usage: meta_diff.py REF_PKG NEW_PKG OUT_JSON"""
import json
import sys

a, b = (json.load(open(f"{d}/subject_meta.json")) for d in sys.argv[1:3])
out = []


def walk(x, y, path):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y)):
            p = f"{path}.{k}" if path else k
            if k not in y:
                out.append({"field": p, "only_in": "reference", "reference": x[k]})
            elif k not in x:
                out.append({"field": p, "only_in": "rebuilt", "rebuilt": y[k]})
            else:
                walk(x[k], y[k], p)
    elif x != y:
        out.append({"field": path, "reference": x, "rebuilt": y})


walk(a, b, "")
json.dump(out, open(sys.argv[3], "w"), indent=1)
print(json.dumps([o["field"] for o in out]))
