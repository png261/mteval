#!/bin/bash
# Final steps on intekcom after every run finished: assemble the sensitivity results, cross-check with Nhóm 2,
# summarize, and build the folder runs/2026-12-01_seeded_faults_mutant_bias (README, SHA256SUMS) for the repo.
set -eu
W=$HOME/IT5440/mteval_bias_2026-12-01
C=$HOME/.cache/mteval/subjects
cd "$W"
python3 -I scripts/assemble_sensitivity.py results
CPUS=${CPUS:-12} bash scripts/run_bias.sh run scripts/crosscheck_nhom2.py results/crosscheck_nhom2.json \
  tcas=results/sensitivity/scores_tcas.npz totinfo=results/sensitivity/scores_totinfo.npz \
  replace=results/sensitivity/scores_replace.npz sqlite=results/sensitivity/scores_sqlite.npz \
  duckdb=results/sensitivity/scores_duckdb.npz
python3 -I scripts/summarize_bias.py results "$C/sqlite" "$C/duckdb"
E=$W/export/runs/2026-12-01_seeded_faults_mutant_bias
rm -rf "$W/export"
mkdir -p "$E/results" "$E/logs"
cp -r scripts core "$E/"
cp -r results/profile results/seeded results/sensitivity "$E/results/"
cp results/summary.json results/crosscheck_nhom2.json results/sqlancer_bug_counts.json results/sqlancer_bugs_fetch.txt "$E/results/"
cp logs/*.log "$E/logs/"
python3 -I scripts/make_readme.py "$E"
(cd "$E" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
du -sh "$E"; find "$E" -type f | wc -l
