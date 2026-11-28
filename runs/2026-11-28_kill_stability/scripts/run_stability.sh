#!/usr/bin/env bash
# Re-run every kill and seeded-fault cell R more times (kill_repeat.py), sharded over cores, one container per shard.
# usage: run_stability.sh R    (tcas: cores 4-5, tot_info: 6-7, replace: 8-11)
set -u
RR=$1
R=$HOME/IT5440/mteval_repro; H=$R/L1; X=$H/sir_mirror/x; U="$(id -u):$(id -g)"; S=$R/stability
mkdir -p $S/tcas $S/totinfo $S/replace
cp $R/notes/kill_repeat.py $H/sir_build/scripts/kill_repeat.py
start() {  # prog mode dir shard n cpu inputs extra_env
  local p=$1 mode=$2 dir=$3 i=$4 n=$5 cpu=$6 inp=$7 x=$8
  tmux new-session -d -s "vietnnq-stab-$p-$i" "docker run --rm --name vietnnq-stab-$p-$i --cpuset-cpus $cpu --memory 2g -u $U \
    -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS=$x -e MULL_CFG=/w/scripts/mull_all.yml \
    -v $H/sir_build:/w:ro -v $inp:/inputs:ro -v $S:$S --entrypoint python3 dc_sqlite:latest \
    /w/scripts/kill_repeat.py $mode $dir $RR $i $n $S/$p/shard$i.jsonl > $S/$p/shard$i.log 2>&1"
}
start tcas tcas /w/out/tcas_xie 0 2 4 $X/tcas/inputs ""
start tcas tcas /w/out/tcas_xie 1 2 5 $X/tcas/inputs ""
start totinfo sir /w/pairs/totinfo_xie 0 2 6 $X/totinfo/inputs ""
start totinfo sir /w/pairs/totinfo_xie 1 2 7 $X/totinfo/inputs ""
for i in 0 1 2 3; do start replace sir /w/pairs/replace_xie $i 4 $((8 + i)) $X/replace/inputs "-D_POSIX_C_SOURCE=200112L"; done
