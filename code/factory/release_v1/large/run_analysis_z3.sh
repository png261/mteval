#!/usr/bin/env bash
# RQ2 B-E1 Z3: ./mc analysis + ./mc repro + rq2_location on the finished 380/380 run (RUN_DONE 2026-11-25 21:18).
# Cores 9,25: inside the team range, not TVM (11-13,27-29); shared with the CVC4 kit verify (8-10,24-26, ~1 core).
log=$HOME/mc_build/logs/analysis_z3.txt; C=9,25
cd "$HOME/mc-validity" || exit 1
echo "== start $(date -Is) commit=$(git rev-parse --short HEAD) mutants=$(ls rq2/data/z3/mutants | wc -l)/380 kit=$(cut -d' ' -f1 rq2/data/z3/.kit_version)" >> "$log"
MC_CPUS=$C ./mc analysis z3 >> "$log" 2>&1; echo "== analysis exit=$? $(date -Is)" >> "$log"
MC_CPUS=$C ./mc repro z3 >> "$log" 2>&1; echo "== repro exit=$? $(date -Is)" >> "$log"
python3 rq2/code/rq2_location.py z3 >> "$log" 2>&1; echo "== rq2_location exit=$? $(date -Is)" >> "$log"
echo "== end $(date -Is)" >> "$log"
