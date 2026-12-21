#!/usr/bin/env python3
"""
RQ3 (mechanism) as the lecturer's feedback (07/12/2026) specifies it: Mantel-Haenszel odds ratio of killing a mutant that sits in the
differential region of a pair versus in the common region.

For a (mutant, pair) with the mutant's code line executed by exactly one arm of the pair the mutant is in the *differential* region;
executed by both arms it is in the *common* region (lines neither arm executes are left out: the pair cannot kill the mutant there).
Outcome = the pair kills the mutant (kill_matrix_strict). Strata = (mutant, MR), so each mutant is compared with itself and the odds ratio is
not confounded by how hard the mutant is. OR > 1: a pair kills more often when the mutant is in the differential region (the premise of the
MC criteria); OR near 1 or < 1: the premise fails. The hypothesis "differential region kills more" is rejected when the 95% CI contains 1.

Per subject: statsmodels StratifiedTable (MH pooled OR, Robins-Breslow-Greenland CI, Cochran-Mantel-Haenszel test, Breslow-Day homogeneity)
and a cluster bootstrap over mutants (pairs of one mutant are not independent, so the analytic CI is optimistic). Across subjects:
random effects (DerSimonian-Laird weights, Hartung-Knapp CI) on the log OR with the bootstrap SE.
Also reports the share of pairs whose two arms have identical coverage (the blind spot of MC).

Run from code/:
    python experiments/analyze_tv2_rq3_mh.py [--out experiments/outputs/tv2_eval_v5/tables] [--boot 300] [--subjects tcas ...]
Writes RQ3_mh_subject.csv, RQ3_mh_pooled.csv and RQ3_mh_summary.txt.
"""
import argparse
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.contingency_tables import StratifiedTable
from statsmodels.stats.meta_analysis import combine_effects

ALL = ["tcas", "totinfo", "replace", "schedule", "schedule2", "print_tokens", "print_tokens2", "grep", "sqlite", "duckdb", "z3"]


def strata_for(sid):
    """One 2x2 table per (mutant, MR): rows = differential / common region, columns = killed / not killed."""
    from mteval.core.subject import Subject
    from mteval.metrics.fault._mutation import drop_excluded_pairs
    subj = Subject(sid)
    tel = subj.telemetry
    clean = json.loads((subj.path / "clean.json").read_text())
    n_pool = len(tel["mr_ids"])
    valid_pair = np.array([str(clean.get(str(i), {}).get("status", "pass")) == "pass" for i in range(n_pool)])
    pairs = np.flatnonzero(valid_pair)
    mr = np.asarray(tel["mr_ids"]).astype(str)[pairs]
    kill = drop_excluded_pairs(np.asarray(tel["kill_matrix_strict"]), tel)[:, pairs]
    gt = np.asarray(tel["mutant_valid"], bool) & np.asarray(tel["mutant_reached"], bool)
    mline = np.asarray(tel["mutant_line"])
    use = gt & (mline >= 0)
    muts = np.flatnonzero(use)
    uniq, inv = np.unique(mline[muts], return_inverse=True)
    lines = tel["lines"]
    arm0 = np.zeros((len(uniq), len(pairs)), bool)
    arm1 = np.zeros((len(uniq), len(pairs)), bool)
    for s in range(0, len(pairs), 400):  # pair blocks keep the memory-mapped array out of RAM
        blk = np.asarray(lines[pairs[s:s + 400]])[:, :, uniq] > 0
        arm0[:, s:s + 400], arm1[:, s:s + 400] = blk[:, 0, :].T, blk[:, 1, :].T
    diff_all, common_all = arm0 != arm1, arm0 & arm1
    D, C = diff_all[inv], common_all[inv]  # (n_used_mutants, n_pairs)
    K = kill[muts]
    tabs, owner = [], []
    for m in sorted(set(mr)):
        sel = mr == m
        kd, nd = (K & D)[:, sel].sum(1), D[:, sel].sum(1)
        kc, nc = (K & C)[:, sel].sum(1), C[:, sel].sum(1)
        ok = (nd > 0) & (nc > 0) & ((kd + kc) > 0) & ((nd - kd) + (nc - kc) > 0)  # a stratum with a zero margin carries no information
        for i in np.flatnonzero(ok):
            tabs.append([kd[i], nd[i] - kd[i], kc[i], nc[i] - kc[i]])
            owner.append(i)
    tabs = np.array(tabs, dtype=float).reshape(-1, 2, 2) if tabs else np.zeros((0, 2, 2))
    info = {"subject": sid, "n_mutants_gt": int(gt.sum()), "n_mutants_with_line": int(use.sum()), "n_pairs": int(len(pairs))}
    # share of pairs whose two arms execute exactly the same lines (all columns, not only the mutant lines)
    same = 0
    for s in range(0, len(pairs), 400):
        blk = np.asarray(lines[pairs[s:s + 400]]) > 0
        same += int((blk[:, 0, :] == blk[:, 1, :]).all(axis=1).sum())
    info["share_pairs_identical_arms"] = same / len(pairs)
    info["share_cells_differential"] = float(D.sum() / max(1, (D | C).sum()))
    info["kill_rate_differential"] = float((K & D).sum() / max(1, D.sum()))
    info["kill_rate_common"] = float((K & C).sum() / max(1, C.sum()))
    return tabs, np.array(owner), info


def mh(tabs):
    st = StratifiedTable(list(tabs)) if len(tabs) else None
    if st is None or not np.isfinite(st.oddsratio_pooled) or st.oddsratio_pooled <= 0:
        return None
    lo, hi = st.oddsratio_pooled_confint()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cmh = st.test_null_odds(correction=True)
        bd = st.test_equal_odds(adjust=True)
    return {"or": float(st.oddsratio_pooled), "ci_lo": float(lo), "ci_hi": float(hi), "p_cmh": float(cmh.pvalue),
            "p_breslow_day": float(bd.pvalue), "logor_se": float(st.logodds_pooled_se)}


def boot_or(tabs, owner, boot, seed):
    """Cluster bootstrap over mutants: resample the mutants, keep all their strata."""
    rng = np.random.default_rng(seed)
    n_mut = owner.max() + 1
    order = np.argsort(owner, kind="stable")
    tabs, owner = tabs[order], owner[order]
    starts = np.searchsorted(owner, np.arange(n_mut + 1))
    out = []
    for _ in range(boot):
        pick = rng.integers(0, n_mut, n_mut)
        idx = np.concatenate([np.arange(starts[m], starts[m + 1]) for m in pick])
        r = StratifiedTable(list(tabs[idx])).oddsratio_pooled if len(idx) else np.nan
        if np.isfinite(r) and r > 0:
            out.append(r)
    return np.array(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path("experiments/outputs/tv2_eval_v5/tables"))
    ap.add_argument("--boot", type=int, default=300)
    ap.add_argument("--subjects", nargs="+", default=ALL)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    rows = []
    for sid in a.subjects:
        tabs, owner, info = strata_for(sid)
        r = mh(tabs)
        if r is None:
            rows.append({**info, "n_strata": len(tabs)})
            print(f"[{sid}] no usable strata", flush=True)
            continue
        b = boot_or(tabs, owner, a.boot, 0)
        lo, hi = np.percentile(b, [2.5, 97.5])
        rows.append({**info, "n_strata": int(len(tabs)), **r, "boot_ci_lo": float(lo), "boot_ci_hi": float(hi),
                     "boot_se_logor": float(np.std(np.log(b), ddof=1)), "n_boot": int(len(b))})
        print(f"[{sid}] OR {r['or']:.2f} analytic [{r['ci_lo']:.2f}, {r['ci_hi']:.2f}] boot [{lo:.2f}, {hi:.2f}] strata {len(tabs)}", flush=True)
    S = pd.DataFrame(rows)
    S.to_csv(a.out / "RQ3_mh_subject.csv", index=False)
    ok = S.dropna(subset=["or"])
    ok = ok[ok.boot_se_logor > 0]
    pooled = {}
    if len(ok) >= 3:
        res = combine_effects(np.log(ok["or"].to_numpy()), (ok.boot_se_logor ** 2).to_numpy(), method_re="dl")
        fr = res.summary_frame()
        dl, hk = fr.loc["random effect"], fr.loc["random effect wls"]
        df = len(ok) - 1
        t = stats.t.ppf(0.975, df)
        se = float(hk["sd_eff"])
        pooled = {"n_subjects": len(ok), "or": float(np.exp(dl["eff"])), "ci_lo": float(np.exp(dl["eff"] - t * se)), "ci_hi": float(np.exp(dl["eff"] + t * se)),
                  "p": float(2 * stats.t.sf(abs(dl["eff"] / se), df)), "tau2": float(res.tau2), "I2": float(res.i2),
                  "n_or_gt_1": int((ok["or"] > 1).sum()), "n_ci_excludes_1": int(((ok.boot_ci_lo > 1) | (ok.boot_ci_hi < 1)).sum())}
        pooled["decision"] = "bác bỏ (CI chứa 1)" if pooled["ci_lo"] <= 1 <= pooled["ci_hi"] else ("OR > 1: kill vùng vi sai nhiều hơn vùng chung" if pooled["ci_lo"] > 1 else "OR < 1")
    pd.DataFrame([pooled]).to_csv(a.out / "RQ3_mh_pooled.csv", index=False)
    with open(a.out / "RQ3_mh_summary.txt", "w", encoding="utf8") as f:
        pd.set_option("display.width", 220)
        cols = ["subject", "n_mutants_gt", "n_mutants_with_line", "n_strata", "share_pairs_identical_arms", "kill_rate_differential", "kill_rate_common",
                "or", "ci_lo", "ci_hi", "boot_ci_lo", "boot_ci_hi", "p_cmh", "p_breslow_day"]
        f.write("== per subject (MH odds ratio: kill | mutant in differential region vs common region; strata = mutant x MR)\n")
        f.write(S[[c for c in cols if c in S]].round(3).to_string(index=False) + "\n\n== random effects across subjects (log OR, bootstrap SE, HKSJ)\n")
        f.write(json.dumps(pooled, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(pooled, ensure_ascii=False))


if __name__ == "__main__":
    main()
