#!/usr/bin/env bash
# RQ2 B-E1 SQLite: ./mc analysis + ./mc repro on the finished 681-mutant run (Chi OK 18/11 21:00)
log=$HOME/mc_build/logs/analysis_sqlite.txt
cd "$HOME/mc-validity" || exit 1
echo "== start analysis $(date -Is) commit=$(git rev-parse --short HEAD)" >> "$log"
./mc analysis sqlite >> "$log" 2>&1; echo "== analysis exit=$? $(date -Is)" >> "$log"
./mc repro sqlite >> "$log" 2>&1; echo "== repro exit=$? $(date -Is)" >> "$log"
