#!/usr/bin/env python3
"""Print a compact view of sens_<name>.json files: per design and ground truth, agreement with G1, top metrics, and
tau / delta-tau (vs C_stmt, 95 % bootstrap CI) of the metrics the slides recommend. Usage: show_sens.py FILE..."""
import json
import sys

SHOW = ["C_stmt", "C_branch", "MC_line", "MC_branch", "mc_hit", "BCMD", "D_info"]
for fn in sys.argv[1:]:
    d = json.load(open(fn))
    print(f"##### {d['subject']}  info={json.dumps(d['info']['notes'])}  killed={d['info']['killed_by_pool']} "
          f"minimal={d['info']['minimal']} dedup={d['info']['dedup']}")
    for design, ds in d["designs"].items():
        print(f" -- design {design}")
        for g, v in ds["gt"].items():
            if not v.get("defined"):
                print(f"   {g:14s} undefined")
                continue
            m = v["metrics"]
            cells = " ".join(f"{x}={m[x]['tau']:+.2f}" + ("*" if x != "C_stmt" and (m[x]['dlo'] > 0 or m[x]['dhi'] < 0) else "")
                             for x in SHOW)
            print(f"   {g:14s} tG1={v['tau_with_G1']:+.2f} rk={v.get('ranking_tau_vs_G1', float('nan')):+.2f} "
                  f"top={','.join(v['ranking'][:3]):32s} {cells}")
