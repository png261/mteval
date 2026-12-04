#!/usr/bin/env python3
"""
Merge several run_tv2_meta_eval.py output folders (e.g. subjects run at different times) into one folder that
analyze_tv2_meta_eval.py and run_tv2_seeded_faults.py can read. The runs must use the same parameters apart from
--subjects, --jobs and --out.

Run from code/:
    python experiments/merge_tv2_runs.py OUT IN1 IN2 [...]
"""
import json
import sys
from pathlib import Path

import pandas as pd

IGNORED = {"subjects", "jobs", "out"}


def main():
    out, ins = Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]]
    infos = [json.loads((p / "run_info.json").read_text()) for p in ins]
    base = {k: v for k, v in infos[0]["params"].items() if k not in IGNORED}
    for p, inf in zip(ins, infos):
        other = {k: v for k, v in inf["params"].items() if k not in IGNORED}
        if other != base:
            sys.exit(f"{p}: parameters differ from {ins[0]}: {other} vs {base}")
    out.mkdir(parents=True, exist_ok=True)
    pd.concat([pd.read_csv(p / "meta.csv") for p in ins]).to_csv(out / "meta.csv", index=False)
    pd.concat([pd.read_csv(p / "suites.csv.gz") for p in ins]).to_csv(out / "suites.csv.gz", index=False)
    merged = {"params": dict(base, subjects=[s for inf in infos for s in inf["subjects"]], out=str(out)),
              "dataset": infos[0].get("dataset"), "merged_from": [str(p) for p in ins], "subjects": {}}
    for inf in infos:
        merged["subjects"].update(inf["subjects"])
    (out / "run_info.json").write_text(json.dumps(merged, indent=2, default=str))
    print(f"[+] merged {len(ins)} runs, {len(merged['subjects'])} subjects -> {out}")


if __name__ == "__main__":
    main()
