"""Short description of a reference package: version, counts, extra mutant fields, kill stability, deviations."""
import json, sys
from collections import Counter
D = sys.argv[1]
jl = lambda f: json.load(open(f"{D}/{f}"))
meta, ms = jl("subject_meta.json"), jl("mutants_all.json")
print(json.dumps({"package_version": meta.get("package_version"), "counts": meta.get("counts"),
                  "mutant_fields": sorted(ms[0]), "cxx_default": dict(Counter(m.get("cxx_default") for m in ms)),
                  "aborted_after_timeouts": dict(Counter(m.get("aborted_after_timeouts") for m in ms)),
                  "with_crashes": sum(1 for m in ms if m["crashes"]), "with_timedout": sum(1 for m in ms if m["timedout"]),
                  "killed": sum(1 for m in ms if m["kills"]), "kill_stability": meta.get("kill_stability"),
                  "ground_truth": meta.get("ground_truth"), "runtime_seed": meta.get("runtime", {}).get("pair_generation_seed"),
                  "deviations": meta.get("deviations"), "seeded_faults": {k: v for k, v in meta.get("seeded_faults", {}).items() if k != "what"}},
                 ensure_ascii=False, indent=1))
