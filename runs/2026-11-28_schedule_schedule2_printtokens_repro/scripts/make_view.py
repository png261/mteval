"""Make a "view" of a SIR pipeline directory: a sibling directory of relative symlinks to the real one, so that the
unmodified sir_pipeline.py / kill_repeat.py can work on a subset of the mutants and write where the real run reads.
  kill: mutants_all.json = only the mutants IDS (same records); mutants/ -> the real mutants/ (results land there).
        `sir_pipeline.py kill VIEW` then runs exactly the pipeline's kill phase for these mutants; the real run skips
        every mutant whose mutants/<k>.json exists, so the work is split without changing any result.
  stab: mutants_all.json -> the real one; mutants/ = a real folder with links to the records of IDS only (kill_repeat.py
        re-runs the mutants whose record exists); faults/ -> the real faults/ only with --faults.
usage: make_view.py SRC VIEW kill|stab IDS [--faults]    (IDS: comma-separated mutant numbers, may be empty)"""
import json
import os
import sys

SRC, VIEW, MODE, IDS = sys.argv[1:5]
FAULTS = "--faults" in sys.argv[5:]
ids = sorted({int(x) for x in IDS.split(",") if x})
src, view = os.path.abspath(SRC), os.path.abspath(VIEW)
assert os.path.dirname(src) == os.path.dirname(view) and src != view, "the view must be a sibling of SRC"
assert not os.path.exists(view), f"{view} exists"
name = os.path.basename(src)
os.makedirs(view)
for e in sorted(os.listdir(src)):
    if e in ("mutants_all.json", "mutants", "faults") or e.endswith(".tmp"):
        continue
    os.symlink(os.path.join("..", name, e), os.path.join(view, e))
allm = json.load(open(os.path.join(src, "mutants_all.json")))
known = {m["k"] for m in allm}
assert set(ids) <= known, f"unknown mutants {sorted(set(ids) - known)}"
if MODE == "kill":
    json.dump([m for m in allm if m["k"] in set(ids)], open(os.path.join(view, "mutants_all.json"), "w"))
    os.symlink(os.path.join("..", name, "mutants"), os.path.join(view, "mutants"))
elif MODE == "stab":
    os.symlink(os.path.join("..", name, "mutants_all.json"), os.path.join(view, "mutants_all.json"))
    os.makedirs(os.path.join(view, "mutants"))
    for k in ids:
        assert os.path.exists(os.path.join(src, "mutants", f"{k}.json")), f"mutant {k} has no record yet"
        os.symlink(os.path.join("..", "..", name, "mutants", f"{k}.json"), os.path.join(view, "mutants", f"{k}.json"))
    if FAULTS:
        assert os.path.isdir(os.path.join(src, "faults"))
        os.symlink(os.path.join("..", name, "faults"), os.path.join(view, "faults"))
else:
    sys.exit(f"unknown mode {MODE}")
print(json.dumps({"view": view, "mode": MODE, "mutants": len(ids), "faults": FAULTS, "entries": sorted(os.listdir(view))}))
