#!/usr/bin/env bash
# Start kill_split.py "run" shards for one print_tokens mutant, one container per shard on its own core, with the image,
# env and mounts of the kill phase of run_sir_level3.sh (/w read-only: the shards only write under $R/ksplit).
# Shards can be started at different times (as cores become free): SHARDS lists "index:core" pairs out of N.
# usage: kill_split.sh K TAG N "i:core i:core ..." [LIMIT]   -> $R/ksplit/m<K>_<TAG>/shard<i>.jsonl|log
#        (validation runs: m98 "0:5" N=1 LIMIT=90, m0 "0:5 1:5" N=2; then kill_split_merge.sh)
set -eu
K=$1; TAG=$2; N=$3; read -ra SH <<< "$4"; LIMIT=${5:-}; P=printtokens; LV=L3
R=$HOME/IT5440/mteval_repro; H=$R/$LV; X=$H/sir_mirror/x; U="$(id -u):$(id -g)"; O=$R/ksplit/m${K}_$TAG
mkdir -p "$O"
cmp -s "$R/notes/kill_split.py" "$R/ksplit/kill_split.py" || cp "$R/notes/kill_split.py" "$R/ksplit/kill_split.py"
for ic in "${SH[@]}"; do
  i=${ic%%:*}; c=${ic##*:}
  echo "$(date '+%F %T') m$K $TAG shard $i/$N core $c${LIMIT:+ limit $LIMIT}" >> "$O/started.txt"
  tmux new-session -d -s "vietnnq-ksplit-$K-$TAG-$i" "docker run --rm --name vietnnq-ksplit-$K-$TAG-$i --cpuset-cpus $c --memory 2g -u $U \
    -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS= -e MULL_CFG=/w/scripts/mull_all.yml \
    -v $H/sir_build:/w:ro -v $X/$P/source.alt/source.orig:/src:ro -v $X/$P/inputs:/inputs:ro -v $R/ksplit:$R/ksplit \
    --entrypoint python3 dc_sqlite:latest $R/ksplit/kill_split.py run /w/pairs/${P}_xie $K $i $N $O/shard$i.jsonl ${LIMIT:+--limit $LIMIT} \
    > $O/shard$i.log 2>&1"
done
