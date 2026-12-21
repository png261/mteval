#!/usr/bin/env bash
# medium tier: SIR grep v5 (GNU grep 2.4.2, seeded faults off) through sir_pipeline.py on core ${SIR_CPU:-28}
G=$HOME/sir_mirror/ctc/ResearchTests/SIR/grep
for ph in ${@:-build list cov clean kill}; do
  docker run --rm --name chi-sir-grep-$ph --cpuset-cpus ${SIR_CPU:-28} --memory 3g -u $(id -u):$(id -g)     -e SAMPLE_N=2000 -e SAMPLE_SEED=2026 -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS="-DHAVE_CONFIG_H -I." -e MULL_CFG=/w/scripts/mull_all.yml     -v $HOME/sir_build:/w -v $G/versions.alt/versions.seeded/v5:/src:ro -v $G/inputs:/inputs:ro     --entrypoint python3 dc_sqlite /w/scripts/sir_pipeline.py $ph /w/pairs/grep_xie || { echo "FAILED grep $ph"; exit 1; }
done
