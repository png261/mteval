#!/usr/bin/env bash
# small tier: coverage, clean, kill for the Siemens programs (Xie MRs), one after another on core ${SIR_CPU:-29}
# PROGS overrides the list (resumable phases: finished coverage lines / mutant files are kept)
cd $HOME/sir_build
for p in ${PROGS:-totinfo replace schedule schedule2 printtokens printtokens2}; do
  echo "== $p start $(date -Is)"
  bash scripts/run_sir_prog.sh $p cov clean kill
  echo "== $p end $(date -Is) rc=$?"
done
