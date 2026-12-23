# experiments/full_v1 — Team 2 full experiment on the MTEval v1 packages

Implementation of the evaluation in Sections IV–V of the paper: size-controlled suites, scoring of every
registered adequacy metric, and the meta-metrics (association, size control, binary outcome).
Results of the runs of 08–09/12/2026 are committed in `results/` and `results_combo/`
(score chunks and suite files are not committed; regenerate them with the commands below).
The `MS_mt_min` columns were refreshed on 18/12/2026, after it was changed to use strict kills; the table of all measures (Table VII of the paper, Table IV in earlier drafts and in the file names) is unchanged.

## Setup

- Data: the published v1 packages (Zenodo 10.5281/zenodo.24424157), unpacked into `$MTEVAL_DATA_DIR`.
- Seeds {42, 1337, 2026}; k ∈ {25, 50, 100}; N = 100 suites per (subject, seed, k, m); m = 1..Ms with every MR
  combination used in turn; ⌊k/m⌋ valid pairs per MR, remainder to random MRs (`common.py`).
- Ground truth `MS_mt_rel_strict` (kills in crash/timeout cells removed); also MS_mt, MS_mt_rel, MS_mt_min.
- Meta-metrics: Kendall τ_b, partial τ given C_line, Δτ vs C_line (paired bootstrap B = 1000, Holm within each
  subject), DerSimonian–Laird pooling; size control; per-fault point-/rank-biserial.

## Reproduce

Run from this folder with the project's Python (≥ 3.10, `pip install -e ".[dev]"` in `code/`).

```bash
export MTEVAL_DATA_DIR=/path/to/v1/packages

# 1. Main run (Table VII of the paper, k-sensitivity, size control, binary outcome)      -> results/
python make_suites.py
python score_metrics.py --subject <name>          # once per subject; resumable
python meta_eval.py
python summarize.py                               # results/SUMMARY.md
python pool_meta.py results/meta                  # registered meta-metrics pooled over subjects, rank agreement, size control
python real_fault_gt.py && python real_fault_gt.py --k 25   # seeded SIR faults and SQLite real bugs as a second ground truth

# 2. Figure 2 by MR combination + Δτ per m + metric cost                  -> results_combo/
export MTEVAL_OUT_DIR=$PWD/results_combo
python make_suites_combo.py --n-combo 50          # 50 suites per MR combination per seed, k = 100
python score_metrics.py --subject <name> --only C_random C_line C_branch C_func MC_line MC_branch MC_func \
       MC_perMR BCMD SCMD C_hit_diff BFHD SFHD MTcov_suite TD_levenshtein TD_lexical TD_tfidf TSDm A_kMR2_line
python profile_cost.py --subject <name>           # time and memory per metric
python meta_combo.py --source combo               # also --source main: same analysis on the main-run suites
python plot_fig2_combo.py --source combo
python combo_summary.py                       # results_combo/COMBO_SUMMARY.md

# 3. The 5 subjects of the first draft of the paper (SQLite, DuckDB, replace, tot_info, tcas): meta step only, same scores; the paper no longer uses this subset
export MTEVAL_SUBSET=paper5
MTEVAL_OUT_DIR=$PWD/results       python meta_eval.py && python summarize.py
MTEVAL_OUT_DIR=$PWD/results_combo python meta_combo.py --source combo && python plot_fig2_combo.py --source combo \
                                  && python combo_summary.py
```

## Results

| File | Content |
|---|---|
| `results/SUMMARY.md`, `results/meta/` | 11 subjects: Table VII of the paper (`table4_rq1.csv`, `table4-rq1*.tex`), pooled τ, k-sensitivity, ground-truth sensitivity, size control, binary outcome, duplicate metrics, `registered_meta.csv` (all registered meta-metrics), `tau_all.csv` |
| `results/SUMMARY_paper5.md`, `results/meta_paper5/` | the same for the 5 subjects of the first draft (not used by the paper) |
| `results/meta_v3/` | main analysis of the paper (v3): Δτ vs C_branch per system, mean + t CI, Holm over the measures defined on ≥ 3 systems (`rq1_primary*.csv`), each system left out in turn (`rq1_leave_one_out.csv`), only the systems shared by the measures (`rq1_common_systems.csv`), robustness (`rq1_robustness.csv`; the alternative ground truths average τ_b over the 3 seeds, as `table4_rq1.csv` holds only the primary one), RQ3 (`rq3_identical.csv`, `rq3_regression.csv`; two more characteristics in `rq3_moderators.csv`), RQ2 protocol factors (`rq2_factors.csv`: change of τ_b per system, mean + t CI); from `paper_v3.py` (`--paper ../../../paper/content` also writes the paper tables). TD_giramata on replace comes from `results/meta/extra_tau.csv` |
| `results/meta_v3/per_system_test.csv` | Δτ vs C_branch within each system for the 4 main measures (paired bootstrap B = 10,000, Holm within system, and over all 36 tests in `p_holm_all`); from `per_system_test.py`. Use this one for per-system significance: the `p_holm` columns of `table4_rq1.csv` and `results_combo` cannot go below 0.05, because B = 1000 gives p ≥ 0.002 and Holm covers 46-122 tests per system |
| `results/meta_v3/rq1_seeded*.csv` | RQ1 check on the 7 SIR systems with the seeded faults as the ground truth: τ_b per system and pooled Δτ vs C_branch; from `seeded_fault_check.py` |
| `results/scores_main_k100.csv.gz`, `results_combo/scores_pooling_m1.csv.gz` | Per-suite scores that `per_system_test.py`, `pooling_m1.py` and `review3_checks.py` read when no score chunks are present: k = 100, m = M_s (11 × 300 suites) and the combination run at m = 1 (150 suites per MR); ground truths, `C_branch`, `C_line` and the main measures; from `pack_scores.py` (regenerated on 23/12/2026 from the Zenodo packages) |
| `results/meta_v3/review3_checks.csv` | Checks asked for by the review of the third submission: mean τ_b of branch coverage at k = 100, Holm over the 19 changes of RQ2, RQ1 with the seven SIR programs as one unit, Holm of the cross-check under several families, spread of MS per system; from `review3_checks.py` |
| `results/meta_v3/kmr_source_overlap.csv` | Source inputs with ≥ 2 and ≥ 3 MRs in the suites of the main analysis (k = 100, m = M_s) and in the pool of valid pairs, for the eight systems where k-MR with q = 3 is defined; from `kmr_source_overlap.py` (needs the packages and the suite files) |
| `results/equivalent/*.csv` | Equivalent mutants (optimised LLVM code equal to the original), one row per mutant and a summary per system; from `equivalent_commands.py`, `equivalent_mutants.py` (inside the Docker images, about 15 minutes on 20 cores) and `equivalent_summary.py` |
| `results/meta/pooled_*.csv`, `pooled_meta_report.md`, `rank_agreement.csv` | registered meta-metrics pooled over subjects (median, IQR) and agreement of their metric rankings with Kendall τ_b |
| `results/meta/real_fault_*` | seeded SIR faults and SQLite real bugs as a second ground truth (k = 100 and 25) |
| `results_combo/COMBO_SUMMARY.md`, `results_combo/meta/` | 11 subjects: τ per MR combination (median/IQR), Δτ vs C_line per m with Holm, the RQ2 trend figure (`fig3_rq2_trend_combo.pdf`) |
| `results_combo/meta/pooling_m1.csv` | RQ2, pooling of MR combinations: pooled and within-MR τ_b on the same suites (m = 1, 150 suites per MR); from `pooling_m1.py` |
| `results_combo/COMBO_SUMMARY_paper5.md`, `results_combo/meta_paper5/` | the same for the 5 subjects of the first draft (not used by the paper) |
| `results_combo/cost/` | time and peak memory of every metric, per subject |
| `results/meta/fig2_tau_vs_m.csv` | τ per m over all suites of that m (MR combinations pooled). Superseded by `results_combo`: pooling MRs inflates τ at small m |
| `*/provenance.txt`, `*/pip_freeze.txt` | commit, dirty files, Python and package versions of each run |
| `results/provenance_clean_rerun.txt`, `pip_freeze_clean_rerun.txt` | the same for the rerun of `results/` on 2026-12-20 from a commit without modified files, and its comparison with the committed values |

`audit_dataset.py` (read-only) prints per-subject counts of pairs, valid pairs, mutants and kills, and verifies
each package's MANIFEST.
