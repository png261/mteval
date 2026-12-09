#!/usr/bin/env bash
# PRELIMINARY DuckDB analysis on the finished mutants (Chi OK 2026-11-20; 9 of 579 still missing: k1309/1314/1317/1323
# running, 5 hang mutants wait for #13) -> rerun when 579/579. Cores 10,26 shared with the two running DuckDB mutants.
log=$HOME/mc_build/logs/analysis_duckdb_prelim.txt
cd "$HOME/mc-validity" || exit 1
echo "== start $(date -Is) commit=$(git rev-parse --short HEAD) mutants=$(ls rq2/data/duckdb/mutants | wc -l)/579" >> "$log"
MC_CPUS=10,26 ./mc analysis duckdb >> "$log" 2>&1; echo "== analysis exit=$? $(date -Is)" >> "$log"
MC_CPUS=10,26 ./mc repro duckdb >> "$log" 2>&1; echo "== repro exit=$? $(date -Is)" >> "$log"
python3 rq2/code/rq2_location.py duckdb >> "$log" 2>&1; echo "== rq2_location exit=$? $(date -Is)" >> "$log"
