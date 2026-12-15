# experiments/tv2_v5 — TV2 cross-check analysis on the 11 MTEval v1 packages

Committed results of the second, separately implemented analysis in Section V of the paper (TV2, Nguyễn Đình Quang Anh):
Table V (Δτ against `C_line`, Hartung–Knapp CI, Holm, MDE), the Mantel–Haenszel odds ratio of RQ3, Table VIII (meta-regression on
system characteristics) and the meta-metric audit. The scripts live one level up (`experiments/*tv2*.py`); `experiments/outputs/` is
git-ignored, so the results of the runs of 08–09/12/2026 are copied here.

## Check the paper's numbers (seconds, no data package needed)
```bash
cd code
python experiments/tv2_v5/check_tables.py     # recomputes Table V, MDE, pooled OR and Table VIII from the per-system CSV files
python experiments/make_tv2_paper_assets.py --inp experiments/tv2_v5/results --paper /tmp/vi --paper-en /tmp/en
                                               # (create /tmp/{vi,en}/tables and /tmp/vi/figures first) writes the paper's TV2 tables and
                                               # \tv... numbers from the committed results; they are identical to paper/content/*/tables
```

## Reproduce from the data packages
```bash
cd code
ZENODO_TOKEN=... python experiments/fetch_tv2_subjects.py            # or: mteval dataset download <subject>
python experiments/run_tv2_meta_eval.py --out experiments/outputs/tv2_eval_v5           # 11 packages; large ones: --shard I/N + merge_tv2_runs.py
python experiments/analyze_tv2_meta_eval.py --inp experiments/outputs/tv2_eval_v5
python experiments/summarize_tv2_eval.py experiments/outputs/tv2_eval_v5 > experiments/outputs/tv2_eval_v5/summary.txt
python experiments/analyze_tv2_rq1_rq2.py experiments/outputs/tv2_eval_v5 --boot 1000
python experiments/analyze_tv2_rq3_mh.py --boot 300
python experiments/analyze_tv2_followup.py experiments/outputs/tv2_eval_v5 --boot 1000
python experiments/make_tv2_paper_assets.py                          # paper/content/{vi,en}/tables/*tv2*, tv2-numbers.tex
```
Quick check on one small package (about 6 minutes): `python experiments/run_tv2_meta_eval.py --subjects tcas --out /tmp/tcas` gives the
tcas rows of `results/meta.csv` exactly. Runtimes, package checksums and the provenance note are in `results/provenance.txt`.

## Files
| File | Content | Used in the paper |
|:---|:---|:---|
| `results/tables/RQ1_delta_subject.csv` | Δτ against C_line per system, k, design, measure; paired bootstrap SE and CI (B = 1000) | input of Table V |
| `results/tables/RQ1_delta_pooled.csv` | pooled Δτ (DerSimonian–Laird, Hartung–Knapp CI), Holm over 17 measures, decision | Table V |
| `results/tables/FU_power.csv` | MDE at 80% power (α = 0.05 and first Holm step) | Table V, column MDE |
| `results/tables/FU_decomposition.csv`, `FU_se_inflation.csv` | Table IV vs Table V; CI when the bootstrap SE is inflated | Section V-A |
| `results/tables/RQ3_mh_subject.csv`, `RQ3_mh_pooled.csv` | Mantel–Haenszel OR per system and pooled | Section V-C |
| `results/tables/FU_moderators.csv`, `FU_moderator_data.csv` | meta-regression on six system characteristics | Table VIII |
| `results/tables/RQ2_regression*.csv` | mixed-effects regressions (design, tier, m, k) | Section V-B |
| `results/tables/B_health.csv`, `A_calibration.csv` | meta-metric audit with oracle / noise / anti controls | Discussion |
| `results/meta.csv`, `seeded_meta.csv` | every meta-metric per cell (496 cells × 21 measures and controls); seeded-fault scores of the 7 SIR programs | all of the above |
| `results/run_info.json`, `provenance.txt`, `pip_freeze.txt` | parameters, package checksums, environment | — |
