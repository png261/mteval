# criterion (1c) for CVC4 with libcvc4.so mutants: re-run 100 killed + 100 survived valid cells (stab_large.py, plain Mull binary)
R=~/mc-validity; O=~/chi/mteval_release/stability_2711; V=$HOME/chi/mteval_release/out_schema_v1/mteval_cvc4_v1/clean.json
i=0
for c in 8 9 10 11 12 13; do
  docker run --rm --name chi-stab-cvc4lib-$i --cpuset-cpus $c --memory 4g -u "$(id -u):$(id -g)" -e HOME=/tmp -e SUBJ=cvc4 -e T_SIDE=60 \
    -e SHARD=$i/6 -e VALID=$V -v $R:$R:ro -v $V:$V:ro -v $HOME/chi/stab_large.py:/k.py:ro --entrypoint python3 dc_cvc4 \
    /k.py $R/common/code/mull $R/rq2/data/cvc4_lib 100 > $O/cvc4lib_large_$i.json 2> $O/cvc4lib_large_$i.err &
  i=$((i + 1))
done
wait; echo "cvc4lib done $(date)" >> $O/done.txt
