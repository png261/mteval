#!/usr/bin/env python3
"""Build a complete prototype MTEval dataset from Defect4MR's B-POCKETFFT-001."""

import difflib
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import time
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(ROOT))
OUT = os.path.join(ROOT, "pocketfft")
SRC_DIR = os.path.join(ROOT, "pocketfft_src")
BUGGY_DIR = os.path.join(ROOT, "pocketfft_buggy")
RUNNER_CPP = os.path.join(ROOT, "pair_runner.cpp")
MANIFEST_PATH = os.path.join(
    REPO_ROOT, "defect4mr/P12-Defect4MR-1.0.1/data/mutation/b-pocketfft-001/mutants/manifest.json"
)

MRS = ["t1_adjoint", "b1_1_det", "b1_2_lin", "b1_3_refl"]
MR_CATEGORIES = {
    "t1_adjoint": "adjoint_identity",
    "b1_1_det": "determinism",
    "b1_2_lin": "linearity",
    "b1_3_refl": "reflection_symmetry",
}
NS = [4, 5, 6, 7, 8, 9, 12, 16, 17]
PAIRS_PER_MR = 30  # 120 pairs total across 4 MRs


def parse_output_summary(stdout):
    parts = stdout.strip().split()
    if len(parts) < 14:
        return {
            "size": 0, "l2": None, "mean": None, "min": None, "max": None, "hash": None,
            "rss_kb": 0, "utime_ms": 0.0, "stime_ms": 0.0,
            "cmps": 0, "geps": 0, "divs": 0, "min_div": 0, "min_cmp_dist": None,
            "full": [],
        }
    vals = [float(x) for x in parts[14].split(",") if x] if len(parts) > 14 else []
    return {
        "size": int(parts[0]),
        "l2": float(parts[1]),
        "mean": float(parts[2]),
        "min": float(parts[3]),
        "max": float(parts[4]),
        "hash": parts[5],
        "rss_kb": int(parts[6]),
        "utime_ms": float(parts[7]),
        "stime_ms": float(parts[8]),
        "cmps": int(parts[9]),
        "geps": int(parts[10]),
        "divs": int(parts[11]),
        "min_div": int(parts[12]),
        "min_cmp_dist": float(parts[13]),
        "full": vals,
    }


def parse_check_output(stdout):
    parts = stdout.strip().split()
    if len(parts) >= 3:
        try:
            max_e = float(parts[1])
            l2_e = float(parts[2])
            rss_kb = int(parts[3]) if len(parts) > 3 else 0
            utime_ms = float(parts[4]) if len(parts) > 4 else 0.0
            stime_ms = float(parts[5]) if len(parts) > 5 else 0.0
            cmps = int(parts[6]) if len(parts) > 6 else 0
            geps = int(parts[7]) if len(parts) > 7 else 0
            divs = int(parts[8]) if len(parts) > 8 else 0
            min_div = int(parts[9]) if len(parts) > 9 else 0
            min_cmp_dist = float(parts[10]) if len(parts) > 10 else None
            return (
                None if math.isnan(max_e) else max_e,
                None if math.isnan(l2_e) else l2_e,
                rss_kb,
                utime_ms,
                stime_ms,
                cmps,
                geps,
                divs,
                min_div,
                min_cmp_dist,
            )
        except ValueError:
            pass
    return None, None, 0, 0.0, 0.0, 0, 0, 0, 0, None


def compute_bug_lines(orig_lines, buggy_lines):
    sm = difflib.SequenceMatcher(None, orig_lines, buggy_lines)
    lines = set()
    for tag, i1, i2, _, _ in sm.get_opcodes():
        if tag != "equal":
            for ln in range(i1 + 1, max(i1 + 2, i2 + 1)):
                lines.add(ln)
    return sorted(lines)


def log2_bucket(cnt):
    if cnt <= 0:
        return 0
    return int(math.floor(math.log2(cnt))) + 1


def parse_gcov(gcov_path):
    """Extract executed lines (bucket & exact), branches (taken counts), and functions from gcov -b -c output."""
    lines_hits = {}
    lines_exact = {}
    branches = set()
    branch_hits = {}
    funcs = set()
    func_hits = {}
    cur_func = 0
    branch_idx = 0
    with open(gcov_path, "r", errors="ignore") as f:
        for raw in f:
            if raw.startswith("function "):
                parts = raw.split()
                if len(parts) >= 4 and parts[2] == "called":
                    try:
                        cnt = int(parts[3])
                        func_hits[cur_func] = cnt
                        if cnt > 0:
                            funcs.add(cur_func)
                    except ValueError:
                        pass
                cur_func += 1
            elif raw.startswith("branch "):
                m = re.match(r"branch\s+\d+\s+taken\s+(\d+)", raw)
                if m:
                    t_cnt = int(m.group(1))
                    branch_hits[branch_idx] = t_cnt
                    if t_cnt > 0:
                        branches.add(branch_idx)
                branch_idx += 1
            else:
                m = re.match(r"^\s*(\d+):\s*(\d+):", raw)
                if m:
                    cnt = int(m.group(1))
                    ln = int(m.group(2))
                    if cnt > 0 and ln > 0:
                        lines_hits[ln] = log2_bucket(cnt)
                        lines_exact[ln] = cnt
    return (
        lines_hits,
        lines_exact,
        sorted(branches),
        branch_hits,
        sorted(funcs),
        func_hits,
        cur_func,
        branch_idx,
    )


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(OUT, "inputs"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "mutants"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "mutants", "patches"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "realbugs", "patches"), exist_ok=True)

    # 1. Compile clean -O2 and clean --coverage binaries
    bin_fast = os.path.join(OUT, "_bin_fast")
    cov_work = tempfile.mkdtemp(prefix="pfft_cov_")
    shutil.copy(os.path.join(SRC_DIR, "pocketfft_hdronly.h"), cov_work)
    shutil.copy(os.path.join(ROOT, "sancov_hook.h"), cov_work)
    shutil.copy(RUNNER_CPP, os.path.join(cov_work, "pair_runner.cpp"))
    bin_cov = os.path.join(cov_work, "pair_runner_cov")

    sancov_flags = ["-fsanitize-coverage=trace-pc-guard,trace-cmp,trace-gep,trace-div"]

    subprocess.run(
        ["clang++", "-std=c++17", "-O2", *sancov_flags, f"-I{ROOT}", f"-I{SRC_DIR}", RUNNER_CPP, "-o", bin_fast],
        check=True,
    )
    subprocess.run(
        ["clang++", "-std=c++17", "-O0", "--coverage", f"-I{cov_work}", os.path.join(cov_work, "pair_runner.cpp"), "-o", bin_cov],
        cwd=cov_work,
        check=True,
    )

    # 2. Generate 120 pairs (30 per MR across 3 suites of 10)
    pairs = []
    clean = {}
    raw_outputs = {}
    pid = 0
    for mr in MRS:
        for s_idx in range(1, 4):
            for k in range(10):
                N = NS[(s_idx * 10 + k) % len(NS)]
                seed = 1000 + pid * 17
                fa_rel = f"inputs/{pid:04d}_a.txt"
                fb_rel = f"inputs/{pid:04d}_b.txt"
                with open(os.path.join(OUT, fa_rel), "w") as fa:
                    fa.write(f"mr={mr}\nside=a\nN={N}\nseed={seed}\n")
                with open(os.path.join(OUT, fb_rel), "w") as fb:
                    fb.write(f"mr={mr}\nside=b\nN={N}\nseed={seed}\n")

                # Run baseline 2 times + per-side output summaries & timing
                t0 = time.perf_counter()
                r1 = subprocess.run([bin_fast, mr, str(N), str(seed), "check"], capture_output=True, text=True)
                r2 = subprocess.run([bin_fast, mr, str(N), str(seed), "check"], capture_output=True, text=True)
                dt = (time.perf_counter() - t0) / 2.0

                ta0 = time.perf_counter()
                ra = subprocess.run([bin_fast, mr, str(N), str(seed), "a"], capture_output=True, text=True)
                time_a_ms = round((time.perf_counter() - ta0) * 1000.0, 3)

                tb0 = time.perf_counter()
                rb = subprocess.run([bin_fast, mr, str(N), str(seed), "b"], capture_output=True, text=True)
                time_b_ms = round((time.perf_counter() - tb0) * 1000.0, 3)

                out_a = parse_output_summary(ra.stdout)
                out_b = parse_output_summary(rb.stdout)
                raw_outputs[f"{pid}_a"] = np.array(out_a["full"], dtype=np.float64)
                raw_outputs[f"{pid}_b"] = np.array(out_b["full"], dtype=np.float64)

                max_err, l2_err, chk_rss, chk_utime, chk_stime, chk_cmps, chk_geps, chk_divs, chk_min_div, chk_min_cmp_dist = parse_check_output(r1.stdout)
                status = "pass" if (r1.returncode == 0 and r2.returncode == 0) else "fail"
                clean[str(pid)] = {
                    "status": status,
                    "exit_code": r1.returncode,
                    "t": round(dt, 6),
                    "time_a_ms": time_a_ms,
                    "time_b_ms": time_b_ms,
                    "rss_kb": max(out_a["rss_kb"], out_b["rss_kb"], chk_rss),
                    "utime_ms": round(out_a["utime_ms"] + out_b["utime_ms"], 3),
                    "stime_ms": round(out_a["stime_ms"] + out_b["stime_ms"], 3),
                    "mr": mr,
                    "N": N,
                    "seed": seed,
                    "mr_delta_max": max_err,
                    "mr_delta_l2": l2_err,
                    "algorithmic_ops": {
                        "total_cmps": out_a["cmps"] + out_b["cmps"],
                        "total_geps": out_a["geps"] + out_b["geps"],
                        "total_divs": out_a["divs"] + out_b["divs"],
                        "min_div_val": min(out_a["min_div"], out_b["min_div"]),
                        "min_cmp_dist": min(
                            out_a["min_cmp_dist"] if out_a["min_cmp_dist"] is not None else 1e9,
                            out_b["min_cmp_dist"] if out_b["min_cmp_dist"] is not None else 1e9,
                        ),
                    },
                    "output_a": {k: v for k, v in out_a.items() if k != "full"},
                    "output_b": {k: v for k, v in out_b.items() if k != "full"},
                }
                pairs.append({
                    "id": pid,
                    "mr": mr,
                    "mr_category": MR_CATEGORIES[mr],
                    "suite": s_idx,
                    "name": f"{mr}_N{N}_s{seed}",
                    "a": fa_rel,
                    "b": fb_rel,
                    "input_features": {
                        "N": N,
                        "seed": seed,
                        "output_dim": out_a["size"],
                    },
                    "algorithmic_ops": clean[str(pid)]["algorithmic_ops"],
                    "time_a_ms": time_a_ms,
                    "time_b_ms": time_b_ms,
                    "rss_kb": clean[str(pid)]["rss_kb"],
                })
                pid += 1

    with open(os.path.join(OUT, "pairs.json"), "w") as f:
        json.dump(pairs, f, indent=2)
    with open(os.path.join(OUT, "clean.json"), "w") as f:
        json.dump(clean, f, indent=2)
    np.savez_compressed(os.path.join(OUT, "outputs.npz"), **raw_outputs)
    print(f"Generated {len(pairs)} pairs & outputs.npz; baseline passes: {sum(1 for v in clean.values() if v['status']=='pass')}/{len(pairs)}")

    # 3. Collect per-side coverage (A and B) via gcov -b -c
    npz_data = {}
    all_lines = set()
    max_branch = 0
    max_func = 0
    raw_cov = {}
    gcno_path = os.path.join(cov_work, "pair_runner_cov-pair_runner.gcno")
    gcda_path = os.path.join(cov_work, "pair_runner_cov-pair_runner.gcda")
    gcov_file = os.path.join(cov_work, "pocketfft_hdronly.h.gcov")

    for p in pairs:
        pid_i = p["id"]
        c = clean[str(pid_i)]
        mr, N, seed = c["mr"], c["N"], c["seed"]
        raw_cov[pid_i] = {}
        for side in ("a", "b"):
            if os.path.exists(gcda_path):
                os.remove(gcda_path)
            for gf in os.listdir(cov_work):
                if gf.endswith(".gcov"):
                    os.remove(os.path.join(cov_work, gf))
            subprocess.run([bin_cov, mr, str(N), str(seed), side], cwd=cov_work, stdout=subprocess.DEVNULL, check=True)
            subprocess.run(["gcov", "-b", "-c", gcno_path], cwd=cov_work, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            lh, l_exact, br, br_hits, fn, fn_hits, nf, nb = parse_gcov(gcov_file)
            all_lines.update(lh.keys())
            max_branch = max(max_branch, nb)
            max_func = max(max_func, nf)
            raw_cov[pid_i][side] = (lh, l_exact, br, br_hits, fn, fn_hits)

    sorted_lines = sorted(all_lines)
    line_to_idx = {ln: idx for idx, ln in enumerate(sorted_lines)}
    for pid_i in range(len(pairs)):
        for side in ("a", "b"):
            lh, l_exact, br, br_hits, fn, fn_hits = raw_cov[pid_i][side]
            l_idxs = np.array([line_to_idx[ln] for ln in sorted(lh.keys())], dtype=np.int32)
            h_vals = np.array([lh[ln] for ln in sorted(lh.keys())], dtype=np.int32)
            exact_h_vals = np.array([l_exact[ln] for ln in sorted(lh.keys())], dtype=np.int64)
            br_vals = np.array(br, dtype=np.int32)
            br_hit_vals = np.array([br_hits.get(b, 0) for b in br], dtype=np.int64)
            fn_vals = np.array(fn, dtype=np.int32)
            fn_hit_vals = np.array([fn_hits.get(f, 0) for f in fn], dtype=np.int64)

            npz_data[f"{pid_i}_{side}_line"] = l_idxs
            npz_data[f"{pid_i}_{side}_hits"] = h_vals
            npz_data[f"{pid_i}_{side}_exact_hits"] = exact_h_vals
            npz_data[f"{pid_i}_{side}_branch"] = br_vals
            npz_data[f"{pid_i}_{side}_branch_hits"] = br_hit_vals
            npz_data[f"{pid_i}_{side}_func"] = fn_vals
            npz_data[f"{pid_i}_{side}_func_hits"] = fn_hit_vals

    np.savez_compressed(os.path.join(OUT, "elements.npz"), **npz_data)
    meta = {
        "kinds": ["line", "branch", "func"],
        "mrs": MRS,
        "n_line": len(sorted_lines),
        "n_branch": max_branch,
        "n_func": max_func,
        "lines": [f"pocketfft_hdronly.h:{ln}" for ln in sorted_lines],
        "has_exact_hits": True,
        "has_branch_hits": True,
        "has_func_hits": True,
    }
    with open(os.path.join(OUT, "elements_meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
    shutil.rmtree(cov_work)
    print(f"Saved elements.npz: {len(sorted_lines)} covered lines, {max_branch} branches, {max_func} funcs (with exact counts)")

    # 4. Run Defect4MR mutants to build Kill Matrix (mutants/*.json) and Patches
    manifest = json.load(open(MANIFEST_PATH))
    orig_hdr = open(os.path.join(SRC_DIR, "pocketfft_hdronly.h")).readlines()
    mut_work = tempfile.mkdtemp(prefix="pfft_mut_")
    muts_all_meta = []
    verify_map = {}

    for m_idx, mut in enumerate(manifest["mutants"]):
        ln_idx = mut["line"] - 1
        mut_hdr = list(orig_hdr)
        if mut_hdr[ln_idx] != mut["orig_line"]:
            print(f"Skipping {mut['id']}: line mismatch")
            continue
        mut_hdr[ln_idx] = mut["mut_line"]

        # Save unified diff patch
        patch_lines = list(difflib.unified_diff(
            orig_hdr, mut_hdr, fromfile="pocketfft_orig.h", tofile=f"pocketfft_m{m_idx:04d}.h"
        ))
        with open(os.path.join(OUT, "mutants", "patches", f"{m_idx:04d}.patch"), "w") as pf:
            pf.writelines(patch_lines)

        with open(os.path.join(mut_work, "pocketfft_hdronly.h"), "w") as hf:
            hf.writelines(mut_hdr)
        mut_bin = os.path.join(mut_work, f"bin_{m_idx}")
        comp = subprocess.run(
            ["clang++", "-std=c++17", "-O2", *sancov_flags, f"-I{ROOT}", f"-I{mut_work}", RUNNER_CPP, "-o", mut_bin],
            capture_output=True,
        )
        reached_pairs = [
            pid_i for pid_i in range(len(pairs))
            if mut["line"] in raw_cov[pid_i]["a"][0] or mut["line"] in raw_cov[pid_i]["b"][0]
        ]
        if comp.returncode != 0:
            mut_rec = {
                "mid": m_idx, "orig_id": mut["id"], "operator": mut["op"], "line": mut["line"],
                "status": "nocompile", "patch_file": f"patches/{m_idx:04d}.patch",
                "kills": [], "crashes": [], "errors": [],
                "kill_types": {}, "mr_deltas": {}, "reached_pairs": reached_pairs, "times": {},
            }
        else:
            kills, crashes, errors, times = [], [], [], {}
            kill_types, mr_deltas, res_usage = {}, {}, {}
            for p in pairs:
                pid_i = p["id"]
                c = clean[str(pid_i)]
                t0 = time.perf_counter()
                try:
                    res = subprocess.run([mut_bin, c["mr"], str(c["N"]), str(c["seed"]), "check"], capture_output=True, text=True, timeout=2.0)
                    times[str(pid_i)] = round(time.perf_counter() - t0, 6)
                    mx_e, l2_e, m_rss, m_utime, m_stime, m_cmps, m_geps, m_divs, m_min_div, m_min_cmp_dist = parse_check_output(res.stdout)
                    res_usage[str(pid_i)] = {
                        "rss_kb": m_rss,
                        "cpu_ms": round(m_utime + m_stime, 3),
                        "cmps": m_cmps,
                        "geps": m_geps,
                        "divs": m_divs,
                    }
                    if res.returncode == 1:
                        kills.append(pid_i)
                        kill_types[str(pid_i)] = "wrong_output"
                        mr_deltas[str(pid_i)] = {"max": mx_e, "l2": l2_e}
                    elif res.returncode != 0:
                        crashes.append(pid_i)
                        kill_types[str(pid_i)] = f"crash_rc_{res.returncode}"
                except subprocess.TimeoutExpired:
                    crashes.append(pid_i)
                    kill_types[str(pid_i)] = "timeout"
            mut_rec = {
                "mid": m_idx, "orig_id": mut["id"], "operator": mut["op"], "line": mut["line"],
                "status": "ok", "patch_file": f"patches/{m_idx:04d}.patch",
                "kills": kills, "crashes": crashes, "errors": errors,
                "kill_types": kill_types, "mr_deltas": mr_deltas, "reached_pairs": reached_pairs,
                "resource_usage": res_usage, "times": times,
            }
            verify_map[str(m_idx)] = {"confirmed": kills}
            os.remove(mut_bin)

        with open(os.path.join(OUT, "mutants", f"{m_idx:04d}.json"), "w") as mf:
            json.dump(mut_rec, mf)
        muts_all_meta.append({
            "mid": m_idx, "orig_id": mut["id"], "operator": mut["op"], "line": mut["line"],
            "status": mut_rec["status"], "patch_file": f"patches/{m_idx:04d}.patch",
            "n_kills": len(mut_rec["kills"]), "n_crashes": len(mut_rec["crashes"]), "n_reached": len(reached_pairs),
        })

    shutil.rmtree(mut_work)
    with open(os.path.join(OUT, "mutants_all.json"), "w") as f:
        json.dump(muts_all_meta, f, indent=2)
    with open(os.path.join(OUT, "verify.json"), "w") as f:
        json.dump(verify_map, f, indent=2)
    killable = sum(1 for m in muts_all_meta if m["n_kills"] > 0)
    print(f"Mutants finished: {len(muts_all_meta)} total, {killable} killable, patches saved")

    # 5. Run Real Bug (buggy commit 076cb3d vs fixed fb21e40)
    buggy_hdr = open(os.path.join(BUGGY_DIR, "pocketfft_hdronly.h")).readlines()
    bug_lines = compute_bug_lines(orig_hdr, buggy_hdr)

    # Save real bug unified diff patch
    rb_patch_lines = list(difflib.unified_diff(
        orig_hdr, buggy_hdr, fromfile="pocketfft_fb21e40_clean.h", tofile="pocketfft_076cb3d_buggy.h"
    ))
    with open(os.path.join(OUT, "realbugs", "patches", "B-POCKETFFT-001.patch"), "w") as pf:
        pf.writelines(rb_patch_lines)

    bug_reached = [
        pid_i for pid_i in range(len(pairs))
        if any(ln in raw_cov[pid_i]["a"][0] or ln in raw_cov[pid_i]["b"][0] for ln in bug_lines)
    ]
    bin_buggy = os.path.join(OUT, "_bin_buggy")
    subprocess.run(["clang++", "-std=c++17", "-O2", *sancov_flags, f"-I{ROOT}", f"-I{BUGGY_DIR}", RUNNER_CPP, "-o", bin_buggy], check=True)
    detect, rb_deltas, rb_kill_types, rb_resources = [], {}, {}, {}
    for p in pairs:
        pid_i = p["id"]
        c = clean[str(pid_i)]
        if c["status"] == "pass":
            rb = subprocess.run([bin_buggy, c["mr"], str(c["N"]), str(c["seed"]), "check"], capture_output=True, text=True)
            mx_e, l2_e, rb_rss, rb_utime, rb_stime, rb_cmps, rb_geps, rb_divs, rb_min_div, rb_min_cmp_dist = parse_check_output(rb.stdout)
            rb_deltas[str(pid_i)] = {"max": mx_e, "l2": l2_e}
            rb_resources[str(pid_i)] = {
                "rss_kb": rb_rss,
                "cpu_ms": round(rb_utime + rb_stime, 3),
                "cmps": rb_cmps,
                "geps": rb_geps,
                "divs": rb_divs,
            }
            if rb.returncode == 1:
                detect.append(pid_i)
                rb_kill_types[str(pid_i)] = "wrong_output"
            elif rb.returncode != 0:
                rb_kill_types[str(pid_i)] = f"crash_rc_{rb.returncode}"
    with open(os.path.join(OUT, "realbugs.json"), "w") as f:
        json.dump({
            "B-POCKETFFT-001": {
                "status": "ok",
                "bug_commit": "076cb3d",
                "fix_commit": "fb21e40",
                "patch_file": "realbugs/patches/B-POCKETFFT-001.patch",
                "bug_file": "pocketfft_hdronly.h",
                "bug_lines": bug_lines,
                "reached_pairs": bug_reached,
                "detect": detect,
                "kill_types": rb_kill_types,
                "mr_deltas": rb_deltas,
                "resource_usage": rb_resources,
            }
        }, f, indent=2)
    os.remove(bin_fast)
    os.remove(bin_buggy)
    print(f"Real bug B-POCKETFFT-001: reached={len(bug_reached)}/{len(pairs)}, detected={len(detect)}/{len(pairs)}")

    # 5b. Save Self-Contained Source Snapshot
    src_out = os.path.join(OUT, "source")
    os.makedirs(src_out, exist_ok=True)
    shutil.copy(os.path.join(SRC_DIR, "pocketfft_hdronly.h"), os.path.join(src_out, "pocketfft_clean.h"))
    shutil.copy(os.path.join(BUGGY_DIR, "pocketfft_hdronly.h"), os.path.join(src_out, "pocketfft_buggy.h"))

    # 5c. Save Formal MR Specification (mr_spec.json)
    mr_spec = {
        "t1_adjoint": {
            "name": "Adjoint Identity of DST-II / DST-III",
            "category": "adjoint_identity",
            "description": "For real matrices, the adjoint of DST-II is proportional to the transpose of DST-III: D2^T == D3.",
            "algebraic_properties": ["linear", "orthogonal_dual", "norm_preserving"],
            "tolerance": 1e-9,
        },
        "b1_1_det": {
            "name": "Determinism / Idempotent Transformation",
            "category": "determinism",
            "description": "Executing identical inputs twice under identical configuration must yield bit-exact outputs.",
            "algebraic_properties": ["deterministic", "zero_residual"],
            "tolerance": 1e-12,
        },
        "b1_2_lin": {
            "name": "Linear Superposition",
            "category": "linearity",
            "description": "DST(alpha * x + beta * y) == alpha * DST(x) + beta * DST(y).",
            "algebraic_properties": ["linear_operator", "homomorphic"],
            "tolerance": 1e-9,
        },
        "b1_3_refl": {
            "name": "Reflection Symmetry of DCT-II",
            "category": "reflection_symmetry",
            "description": "Reversing the input array in DCT-II produces alternating sign flips in the output.",
            "algebraic_properties": ["reflection_dual", "sign_alternating", "norm_preserving"],
            "tolerance": 1e-9,
        },
    }
    with open(os.path.join(OUT, "mr_spec.json"), "w") as f:
        json.dump(mr_spec, f, indent=2)

    # 5d. Precompute Pairwise Distance Matrices (distances.npz)
    n_p = len(pairs)
    input_dist = np.zeros((n_p, n_p), dtype=np.float32)
    cov_jaccard = np.zeros((n_p, n_p), dtype=np.float32)
    output_dist = np.zeros((n_p, n_p), dtype=np.float32)
    max_out_len = max(len(raw_outputs[f"{i}_a"]) for i in range(n_p))
    pad_outputs = np.zeros((n_p, max_out_len), dtype=np.float32)
    for i in range(n_p):
        oa = raw_outputs[f"{i}_a"]
        pad_outputs[i, :len(oa)] = oa

    for i in range(n_p):
        ci = clean[str(i)]
        si = set(raw_cov[i]["a"][0].keys()) | set(raw_cov[i]["b"][0].keys())
        for j in range(i, n_p):
            cj = clean[str(j)]
            sj = set(raw_cov[j]["a"][0].keys()) | set(raw_cov[j]["b"][0].keys())
            d_in = float(abs(ci["N"] - cj["N"]) + (0.0 if ci["mr"] == cj["mr"] else 10.0))
            input_dist[i, j] = input_dist[j, i] = d_in
            u = len(si | sj)
            d_cov = float(1.0 - (len(si & sj) / u)) if u > 0 else 0.0
            cov_jaccard[i, j] = cov_jaccard[j, i] = d_cov
            d_out = float(np.linalg.norm(pad_outputs[i] - pad_outputs[j]))
            output_dist[i, j] = output_dist[j, i] = d_out

    np.savez_compressed(
        os.path.join(OUT, "distances.npz"),
        input_dist=input_dist,
        coverage_jaccard=cov_jaccard,
        output_dist=output_dist,
    )
    print("Precomputed distances.npz (120x120 matrices for input, coverage Jaccard, and output)")

    # 5e. Precompute Mutant Subsumption & Dominance Graph (mutant_subsumption.json)
    kill_sets = {}
    for mf_name in sorted(os.listdir(os.path.join(OUT, "mutants"))):
        if mf_name.endswith(".json") and mf_name != "mutants_all.json":
            mdata = json.load(open(os.path.join(OUT, "mutants", mf_name)))
            if mdata["kills"]:
                kill_sets[mdata["mid"]] = set(mdata["kills"])

    subsumed_by = {}
    for m1, k1 in kill_sets.items():
        subsumed_by[m1] = [m2 for m2, k2 in kill_sets.items() if m1 != m2 and k1.issubset(k2)]

    minimal_mutants = [
        m for m, parent_list in subsumed_by.items() if not parent_list
    ]
    with open(os.path.join(OUT, "mutant_subsumption.json"), "w") as f:
        json.dump({
            "n_killable_mutants": len(kill_sets),
            "minimal_mutants": sorted(minimal_mutants),
            "subsumption_graph": subsumed_by,
        }, f, indent=2)
    print(f"Computed mutant_subsumption.json: {len(minimal_mutants)} minimal (hardest) mutants identified")

    # 5f. Precompute SBFL Fault Localization Spectra (sbfl_spectra.npz)
    n_lines = len(sorted_lines)
    pair_exec = np.zeros((n_p, n_lines), dtype=np.int32)
    for p_idx in range(n_p):
        for ln in (set(raw_cov[p_idx]["a"][0].keys()) | set(raw_cov[p_idx]["b"][0].keys())):
            if ln in line_to_idx:
                pair_exec[p_idx, line_to_idx[ln]] = 1

    rb_fail = np.zeros(n_p, dtype=np.int32)
    for p_idx in detect:
        rb_fail[p_idx] = 1

    # e_f, e_p, n_f, n_p for real bug
    rb_ef = np.sum((pair_exec == 1) & (rb_fail[:, None] == 1), axis=0)
    rb_ep = np.sum((pair_exec == 1) & (rb_fail[:, None] == 0), axis=0)
    rb_nf = np.sum((pair_exec == 0) & (rb_fail[:, None] == 1), axis=0)
    rb_np = np.sum((pair_exec == 0) & (rb_fail[:, None] == 0), axis=0)
    rb_spectra = np.stack([rb_ef, rb_ep, rb_nf, rb_np], axis=-1)  # shape (761, 4)

    np.savez_compressed(
        os.path.join(OUT, "sbfl_spectra.npz"),
        realbug_spectra=rb_spectra,
        lines=np.array(sorted_lines, dtype=np.int32),
    )
    print(f"Precomputed sbfl_spectra.npz for {n_lines} lines")

    # 5g. Write Subject Static Metadata (subject_meta.json)
    subject_meta = {
        "schema_version": "mteval-v1.2-deep-telemetry",
        "source_benchmark": "Defect4MR-1.0.1",
        "subject_id": "B-POCKETFFT-001",
        "language": "C++17",
        "domain": "Numerical / FFT",
        "source_file": "pocketfft_hdronly.h",
        "loc": len(orig_hdr),
        "n_covered_lines": len(sorted_lines),
        "n_branches": max_branch,
        "n_funcs": max_func,
        "n_mrs": len(MRS),
        "mrs": MRS,
        "mr_categories": MR_CATEGORIES,
        "n_pairs": len(pairs),
        "n_mutants_total": len(muts_all_meta),
        "n_mutants_killable": killable,
        "n_minimal_mutants": len(minimal_mutants),
        "n_realbugs": 1,
        "realbug_detect_count": len(detect),
        "telemetry_features": [
            "full_raw_outputs_npz",
            "exact_line_hit_counts",
            "exact_branch_hit_counts",
            "exact_func_hit_counts",
            "llvm_sancov_total_comparisons",
            "llvm_sancov_total_gep_lookups",
            "llvm_sancov_total_divisions",
            "llvm_sancov_min_divisor",
            "llvm_sancov_min_cmp_distance",
            "memory_peak_rss_kb",
            "cpu_user_sys_time_ms",
            "per_pair_mr_deltas_max_l2",
            "unified_diff_patches_for_all_mutants",
            "unified_diff_patch_for_real_bug",
            "pie_reachability_flags_for_mutants_and_bug",
            "precomputed_pairwise_distances_120x120",
            "precomputed_mutant_subsumption_graph",
            "precomputed_sbfl_spectra_761_lines",
            "self_contained_source_snapshot",
            "formal_mr_specifications",
        ],
    }
    with open(os.path.join(OUT, "subject_meta.json"), "w") as f:
        json.dump(subject_meta, f, indent=2)

    # 6. Write MANIFEST.sha256
    manifest_lines = []
    for root_d, _, files in sorted(os.walk(OUT)):
        for fn in sorted(files):
            if fn == "MANIFEST.sha256":
                continue
            fp = os.path.join(root_d, fn)
            rel = os.path.relpath(fp, OUT)
            h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
            manifest_lines.append(f"{h}  {rel}\n")
    with open(os.path.join(OUT, "MANIFEST.sha256"), "w") as f:
        f.writelines(manifest_lines)
    print("Wrote MANIFEST.sha256 with", len(manifest_lines), "entries")


if __name__ == "__main__":
    main()
