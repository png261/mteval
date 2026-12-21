#!/usr/bin/env python3
"""Metamorphic pairs for SIR tcas from the three MRs of Xie, Wong, Chen, Xu, "Metamorphic slice", IST 55(5) 2013,
Sec. 4.1.3.4 (MR1 Own/Other_Tracked_Alt, MR2 Up/Down_Separation, MR3 Alt_Layer_Value). Source tests = SIR universe.
Follow-ups that depend on O_s use the ORIGINAL program's output, so every pair has fixed inputs (a, b); the relation
checked on any version is O_f == O_s. Free choices the paper leaves open (how much to move a value) use a seeded RNG.
A source test is ineligible for an MR when the paper's construction is impossible (e.g. Z out of range).
Usage: gen_tcas_xie.py <universe> <orig.exe> <out_dir> [seed]"""
import json, random, subprocess, sys
from pathlib import Path

uni, exe, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
rng = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 20261123)
out.mkdir(parents=True, exist_ok=True)
UP, DOWN, UNRES = 1, 2, 0
# argv order in tcas.c main()
CVS, HC, TTRV, OWN, OWN_RATE, OTHER, ALV, UPS, DOWNS, ORAC, OCAP, CI = range(12)


def run(args):
    r = subprocess.run([exe, *map(str, args)], capture_output=True, text=True, timeout=10)
    return r.stdout.strip()


def mr1(s, o):  # Own_Tracked_Alt / Other_Tracked_Alt around their average
    f = list(s); ave = (s[OWN] + s[OTHER]) // 2
    if o == UP:      f[OWN], f[OTHER] = ave - 1, ave + 1
    elif o == DOWN:  f[OWN], f[OTHER] = ave + 1, ave - 1
    else:            f[OWN] = f[OTHER] = ave
    return f


def mr2(s, o):  # Up_Separation / Down_Separation
    f = list(s); y1, y2 = s[UPS], s[DOWNS]; off = 100 if s[CI] == 1 else 0
    if o == UP:  # Y1f = Y1s, Y2f < Y2s
        f[DOWNS] = rng.randint(min(0, y2 - 1), y2 - 1)
    elif o == DOWN:  # Y1f > Y1s, Y2f = Y2s, Y1f + off <= Y2f
        hi = y2 - off
        if hi <= y1: return None
        f[UPS] = rng.randint(y1 + 1, hi)
    else:  # Y1f < Y1s, Y2f > Y2s, sign(Y1 - (Y2 - off)) preserved
        g = y1 - (y2 - off)
        if g < 0:
            f[UPS] = y1 - rng.randint(1, 100); f[DOWNS] = y2 + rng.randint(1, 100)
        elif g >= 3:
            d1 = rng.randint(1, g - 2); d2 = rng.randint(1, g - 1 - d1)
            f[UPS], f[DOWNS] = y1 - d1, y2 + d2
        else:
            return None
    return f


def mr3(s, o):  # Alt_Layer_Value
    f = list(s); z = s[ALV]
    up = o == UP or (o == UNRES and s[OWN] > s[OTHER])
    if up:
        if not 0 <= z < 3: return None
        f[ALV] = z + 1
    else:
        if not 0 < z <= 3: return None
        f[ALV] = z - 1
    return f


MRS = {"xie_mr1": mr1, "xie_mr2": mr2, "xie_mr3": mr3}
tests = [list(map(int, l.split())) for l in open(uni) if l.strip()]
pairs, stats = [], {m: {"eligible": 0, "ineligible": 0, "same_input": 0, "violated_on_orig": 0} for m in MRS}
for i, s in enumerate(tests):
    o_s = run(s)
    if len(s) != 12 or not o_s.lstrip("-").isdigit():
        for st in stats.values(): st["ineligible"] += 1
        continue
    for name, fn in MRS.items():
        f = fn(s, int(o_s))
        st = stats[name]
        if f is None: st["ineligible"] += 1; continue
        if f == s: st["same_input"] += 1; continue
        o_f = run(f)
        st["eligible"] += 1
        if o_f != o_s: st["violated_on_orig"] += 1
        pairs.append({"id": f"{name}_t{i + 1}", "mr": name, "src_test": i + 1, "a": s, "b": f, "o_a": o_s, "o_b": o_f, "holds_on_orig": o_f == o_s})
json.dump(pairs, open(out / "pairs.json", "w"))
json.dump(stats, open(out / "gen_stats.json", "w"), indent=1)
print(json.dumps(stats))
