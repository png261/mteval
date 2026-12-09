#!/usr/bin/env python3
"""
Merge several run_tv2_meta_eval.py output folders (subjects run at different times, or --shard parts of one subject) into one folder that
analyze_tv2_meta_eval.py and run_tv2_seeded_faults.py can read. The runs must use the same parameters apart from
--subjects, --jobs and --out.

Run from code/:
    python experiments/merge_tv2_runs.py OUT IN1 IN2 [...]
    python experiments/merge_tv2_runs.py --patch OUT BASE PATCH1 [PATCH2 ...]

--patch: BASE is a full run; each PATCH was run with --metrics for some metrics and some subjects. For those subjects
and metrics the rows of BASE (meta.csv and suites.csv.gz) are replaced by the PATCH rows; the CTRL_* controls and every
other metric stay as in BASE (suites are drawn from the same seeds, so they are identical).
"""
import json
import sys
from pathlib import Path

import pandas as pd

IGNORED = {"subjects", "jobs", "out", "metrics", "shard"}


def patch(out, base, patches):
    meta, suites = pd.read_csv(base / "meta.csv"), pd.read_csv(base / "suites.csv.gz")
    info = json.loads((base / "run_info.json").read_text())
    for p in patches:
        pi = json.loads((p / "run_info.json").read_text())
        subs, mets = set(pi["subjects"]), set(pi["params"]["metrics"] or [])
        if not mets:
            sys.exit(f"{p} was not run with --metrics")
        pm, ps = pd.read_csv(p / "meta.csv"), pd.read_csv(p / "suites.csv.gz")
        pm, ps = pm[pm.metric.isin(mets)], ps[ps.metric.isin(mets)]
        meta = pd.concat([meta[~(meta.subject.isin(subs) & meta.metric.isin(mets))], pm])
        suites = pd.concat([suites[~(suites.subject.isin(subs) & suites.metric.isin(mets))], ps])
        info.setdefault("patched", []).append({"from": str(p), "subjects": sorted(subs), "metrics": sorted(mets)})
    out.mkdir(parents=True, exist_ok=True)
    meta.to_csv(out / "meta.csv", index=False)
    suites.to_csv(out / "suites.csv.gz", index=False)
    (out / "run_info.json").write_text(json.dumps(info, indent=2, default=str))
    print(f"[+] patched {base} with {len(patches)} runs -> {out}")


def main():
    if sys.argv[1] == "--patch":
        patch(Path(sys.argv[2]), Path(sys.argv[3]), [Path(p) for p in sys.argv[4:]])
        return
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
        for sid, si in inf["subjects"].items():
            if sid in merged["subjects"]:  # another shard of the same subject: add its scenarios
                m = merged["subjects"][sid]
                if m["manifest_md5"] != si["manifest_md5"]:
                    sys.exit(f"{sid}: shards were run on different packages")
                m["cells"] += si["cells"]
                m["seconds"] += si["seconds"]
            else:
                merged["subjects"][sid] = si
    merged["params"]["subjects"] = list(dict.fromkeys(merged["params"]["subjects"]))
    metric_sets = {json.dumps(inf["params"].get("metrics")) for inf in infos}
    if len(metric_sets) == 1:  # shards of one --metrics run stay usable as --patch input
        merged["params"]["metrics"] = infos[0]["params"].get("metrics")
    (out / "run_info.json").write_text(json.dumps(merged, indent=2, default=str))
    print(f"[+] merged {len(ins)} runs, {len(merged['subjects'])} subjects -> {out}")


if __name__ == "__main__":
    main()
