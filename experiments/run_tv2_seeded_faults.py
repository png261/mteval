#!/usr/bin/env python3
"""
Second ground truth for the SIR subjects: hand-seeded SIR faults (faults/vN.json in the package).

Re-draws exactly the suites of run_tv2_meta_eval.py (same scenarios and seeds), computes for each suite
    SF = share of the built seeded fault versions whose MR is violated by at least one pair of the suite
(faults/orig.json is the control and is excluded), joins it with the per-suite metric scores of that run,
and scores every metric against SF with Kendall tau-b and the TV2 meta-metrics.

Run from code/ after run_tv2_meta_eval.py:
    python experiments/run_tv2_seeded_faults.py [--inp experiments/outputs/tv2_meta_eval]
Writes seeded_meta.csv next to the inputs.
"""
import argparse
import json
import warnings
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

from run_tv2_meta_eval import scenarios

SIR = ["tcas", "replace", "totinfo"]


def main():
    warnings.filterwarnings("ignore")
    from mteval.core.subject import Subject
    from mteval.meta_metrics import META_METRICS, kendall_tau
    ap = argparse.ArgumentParser()
    ap.add_argument("--inp", type=Path, default=Path("experiments/outputs/tv2_meta_eval"))
    args = ap.parse_args()
    info = json.loads((args.inp / "run_info.json").read_text())
    p = info["params"]
    suites_df = pd.read_csv(args.inp / "suites.csv.gz")
    META = {n: m for n, m in META_METRICS.items() if m.group in ("decision", "diagnostic", "dispersion")}
    rows, fault_info = [], {}
    for sid in [s for s in SIR if s in info["subjects"]]:
        subj = Subject(sid)
        tel = subj.telemetry
        clean = json.loads((subj.path / "clean.json").read_text())
        mr = np.asarray(tel["mr_ids"]).astype(str)
        n_pool = len(mr)
        valid = np.array([str(clean.get(str(i), {}).get("status", "pass")) == "pass" for i in range(n_pool)])
        versions = []
        for f in sorted((subj.path / "faults").glob("v*.json")):
            rec = json.loads(f.read_text())
            if rec.get("built", True):
                row = np.zeros(n_pool, bool)
                row[[k for k in rec.get("kills", []) if 0 <= k < n_pool]] = True
                versions.append(row)
        F = np.array(versions)
        fault_info[sid] = {"versions": len(F), "detected_by_pool": int(F[:, valid].any(axis=1).sum())}
        mrs = sorted(set(mr))
        for m_size, label, combo in scenarios(mrs, p["max_combos"], np.random.default_rng(2026)):
            pool = np.flatnonzero(valid & np.isin(mr, combo))
            for k in p["k"]:
                for seed in p["seeds"]:
                    rng = np.random.default_rng([seed, k, zlib.crc32(label.encode())])
                    suites = [np.sort(rng.choice(pool, size=min(k, len(pool)), replace=False)) for _ in range(p["suites"])]
                    sf = np.array([F[:, s].any(axis=1).mean() for s in suites])
                    cell = suites_df[(suites_df.subject == sid) & (suites_df.scenario == label) & (suites_df.k == k) &
                                     (suites_df.seed == seed)]
                    ms = cell[cell.metric == "CTRL_oracle"].sort_values("suite")["score"].to_numpy()
                    for met, g in cell.groupby("metric"):
                        sc = g.sort_values("suite")["score"].to_numpy()
                        ok = np.isfinite(sc)
                        base = {"subject": sid, "m": str(m_size), "scenario": label, "k": k, "seed": seed, "metric": met,
                                "sf_mean": float(sf.mean()), "sf_std": float(sf.std()), "sf_distinct": int(len(np.unique(sf))),
                                "tau_ms_vs_sf": kendall_tau(ms, sf)[0]}
                        if ok.sum() < 5:
                            rows.append(base)
                            continue
                        t, pv = kendall_tau(sc[ok], sf[ok])
                        row = {**base, "kendall_tau": t, "kendall_p": pv}
                        for name, mm in META.items():
                            row[name] = float(mm.func(sc[ok], sf[ok], None))
                        rows.append(row)
        print(f"[+] {sid}: {fault_info[sid]}")
    pd.DataFrame(rows).to_csv(args.inp / "seeded_meta.csv", index=False)
    (args.inp / "seeded_info.json").write_text(json.dumps(fault_info, indent=2))
    print(f"[+] wrote {args.inp / 'seeded_meta.csv'}")


if __name__ == "__main__":
    main()
