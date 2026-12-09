# Full v1 experiment (Team 2: metrics × meta-metrics)

Reproduces Table IV, Figure 2 data, k-sensitivity, size control and per-fault binary outcome
for all registered adequacy metrics on the 11 published v1 subjects.

| Setting | Value |
|---|---|
| Subjects | tcas, totinfo, replace, schedule, schedule2, print_tokens, print_tokens2, grep, sqlite, duckdb, z3 |
| Pairs | valid only (`clean.json` status `pass`) |
| Suites | N = 100 per (subject, seed, k, m); seeds {42, 1337, 2026}; k ∈ {25, 50, 100}; m = 1..Ms, all MR combinations used in turn; ⌊k/m⌋ pairs per MR, remainder to random MRs |
| Ground truth | `MS_mt_rel_strict` (checks: `MS_mt_rel`, `MS_mt`, `MS_mt_min`), kill matrices restricted to valid pairs |
| Table IV | k = 100, m = Ms, 3 seeds pooled (300 suites): τ_b, Δτ vs `C_line` (paired bootstrap over suites, B = 1000) with Holm, partial τ given `C_line`, DerSimonian–Laird pooled τ |
| Binary outcome | per-fault point/rank-biserial: SIR seeded faults (`faults/v*.json`, strict kills), SQLite real bugs (`realbugs.json`, status ok) |
| Undefined | constant metric or ground truth → NaN / "—", never 0 |

## Run (server)
```bash
cd code/experiments/full_v1
bash run_full.sh smoke                    # timing + runtime estimate (results_smoke/)
tmux new -s full                          # or: nohup bash run_full.sh full > /dev/null 2>&1 &
JOBS=4 bash run_full.sh full              # resumable: rerun the same command after a crash
bash run_full.sh meta                     # recompute tables only
```
Data: `MTEVAL_DATA_DIR` (default `/home/intekcom/mteval_1/data_duc`) with `manifests.sha256`;
the run stops if the packages changed. Results: `results/meta/report.md`, `results/meta/*.csv`,
`results/meta/table4-rq1.tex`; provenance (commit, pip freeze, manifests) in `results/`.

Other members' metrics are scored automatically (every registered metric except the
`mutation` / `fault_detection` categories), so all of Team 2 shares one set of suites and scores.
