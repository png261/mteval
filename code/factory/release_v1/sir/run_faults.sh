#!/usr/bin/env bash
# SIR seeded faults (phase "faults") for the packaged programs, one after another on core $SIR_CPU. Resumable:
# finished versions (faults/<v>.json) are kept. usage: SIR_CPU=<core> [PROGS="tcas ..."] bash run_faults.sh
cd "$HOME/sir_build" || exit 1
U="$(id -u):$(id -g)"; X=$HOME/sir_mirror/x
for p in ${PROGS:-tcas totinfo replace schedule schedule2 grep}; do
  echo "== $p faults start $(date -Is)"
  case $p in
    tcas)
      docker run --rm --name chi-sir-tcas-faults --cpuset-cpus "$SIR_CPU" --memory 2g -u "$U" \
        -v "$HOME/sir_build:/w" -v "$X/tcas/source.alt/source.orig:/src:ro" -v "$X/tcas/versions.alt/versions.orig:/vers:ro" \
        --entrypoint python3 dc_sqlite /w/scripts/sir_tcas_pipeline.py faults /src /w/out/tcas_xie ;;
    grep)
      G=$HOME/sir_mirror/ctc/ResearchTests/SIR/grep
      docker run --rm --name chi-sir-grep-faults --cpuset-cpus "$SIR_CPU" --memory 3g -u "$U" \
        -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS="-DHAVE_CONFIG_H -I." -e FAULT_SEEDS=/src/FaultSeeds.h \
        -v "$HOME/sir_build:/w" -v "$G/versions.alt/versions.seeded/v5:/src:ro" -v "$G/inputs:/inputs:ro" \
        --entrypoint python3 dc_sqlite /w/scripts/sir_pipeline.py faults /w/pairs/grep_xie ;;
    *)
      x=""; [ "$p" = replace ] && x="-D_POSIX_C_SOURCE=200112L"
      docker run --rm --name "chi-sir-$p-faults" --cpuset-cpus "$SIR_CPU" --memory 2g -u "$U" \
        -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS="$x" \
        -v "$HOME/sir_build:/w" -v "$X/$p/source.alt/source.orig:/src:ro" -v "$X/$p/inputs:/inputs:ro" \
        -v "$X/$p/versions.alt/versions.orig:/vers:ro" \
        --entrypoint python3 dc_sqlite /w/scripts/sir_pipeline.py faults "/w/pairs/${p}_xie" ;;
  esac
  rc=$?; [ $rc = 0 ] || echo "FAILED $p faults rc=$rc"
  echo "== $p faults end $(date -Is) rc=$rc"
done
