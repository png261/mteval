#!/usr/bin/env bash
# grep, supplementary MRs of Ren et al. IST 2026 (pairs from grep_gen_ren.py in ~/sir_build/pairs/grep_ren), same
# settings as run_grep.sh. The kill phase reuses grep_xie's mutant sample (sample.json is copied before kill, after
# checking that `list` gave the same mutants), so both pair sets are scored on the same 1,586 mutants.
#   CORES="24 25 26" bash run_grep_ren.sh build list cov clean kill   (kill runs one K_SHARD container per core)
G=$HOME/sir_mirror/ctc/ResearchTests/SIR/grep
D=$HOME/sir_build/pairs/grep_ren
CORES=(${CORES:-24})
dr() {  # name core phase [extra docker args]
  docker run --rm --name chi-sir-grepren-$1 --cpuset-cpus $2 --memory 3g -u $(id -u):$(id -g) \
    -e SAMPLE_N=2000 -e SAMPLE_SEED=2026 -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS="-DHAVE_CONFIG_H -I." \
    -e MULL_CFG=/w/scripts/mull_all.yml "${@:4}" \
    -v $HOME/sir_build:/w -v $G/versions.alt/versions.seeded/v5:/src:ro -v $G/inputs:/inputs:ro \
    --entrypoint python3 dc_sqlite /w/scripts/sir_pipeline.py $3 /w/pairs/grep_ren
}
for ph in ${@:-build list cov clean kill}; do
  if [ "$ph" = kill ]; then
    # mutant ids carry the build path (/w/pairs/<dir>/build/...): compare with it normalised
    sed "s#/w/pairs/grep_ren/#/w/pairs/grep_xie/#g" $D/mutants_all.json | cmp -s - $HOME/sir_build/pairs/grep_xie/mutants_all.json \
      || { echo "mutant list differs from grep_xie"; exit 1; }
    [ -f $D/sample.json ] || cp $HOME/sir_build/pairs/grep_xie/sample.json $D/sample.json
    n=${#CORES[@]}
    for i in "${!CORES[@]}"; do
      dr kill$i ${CORES[$i]} kill -e K_SHARD=$i/$n > $HOME/sir_build/logs/grep_ren_kill$i.txt 2>&1 &
    done
    wait
    echo "kill records: $(ls $D/mutants | wc -l) / $(python3 -c "import json;print(len(json.load(open('$D/sample.json'))['sample']))")"
  else
    dr $ph ${CORES[0]} $ph || { echo "FAILED grep_ren $ph"; exit 1; }
  fi
done
