#!/usr/bin/env bash
# RQ2 B-E1 CVC4: ./mc analysis + ./mc repro + rq2_location on the finished 39 reached of 125 (RUN_DONE 2026-11-26 16:21).
# Core 24: idle since SIR grep kill stopped 26/11 22:20; not TVM (11-13,27-29) nor epic_villani (8-10,25,26).
log=$HOME/mc_build/logs/analysis_cvc4.txt; C=24
cd "$HOME/mc-validity" || exit 1
echo "== start $(date -Is) commit=$(git rev-parse --short HEAD) mutants=$(ls rq2/data/cvc4/mutants | wc -l) kit=$(cut -d' ' -f1 rq2/data/cvc4/.kit_version)" >> "$log"
MC_CPUS=$C ./mc analysis cvc4 >> "$log" 2>&1; echo "== analysis exit=$? $(date -Is)" >> "$log"
MC_CPUS=$C ./mc repro cvc4 >> "$log" 2>&1; echo "== repro exit=$? $(date -Is)" >> "$log"
python3 rq2/code/rq2_location.py cvc4 >> "$log" 2>&1; echo "== rq2_location exit=$? $(date -Is)" >> "$log"
echo "== end $(date -Is)" >> "$log"
