#!/usr/bin/env bash
# usage: run_sir_prog.sh <prog> [phases...]   runs sir_pipeline.py phases in dc_sqlite on core ${SIR_CPU:-29}
p=$1; shift; phases=${@:-build list cov clean kill}
x=""; [ "$p" = replace ] && x="-D_POSIX_C_SOURCE=200112L"
for ph in $phases; do
  docker run --rm --name chi-sir-$p-$ph --cpuset-cpus ${SIR_CPU:-29} --memory 2g -u $(id -u):$(id -g)     -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS="$x" -e MULL_CFG=/w/scripts/mull_all.yml     -v $HOME/sir_build:/w -v $HOME/sir_mirror/x/$p/source.alt/source.orig:/src:ro -v $HOME/sir_mirror/x/$p/inputs:/inputs:ro     --entrypoint python3 dc_sqlite /w/scripts/sir_pipeline.py $ph /w/pairs/${p}_xie || { echo "FAILED $p $ph"; exit 1; }
done
