#!/usr/bin/env bash
# Merge the shards of kill_split.sh into one mutant record (kill_split.py merge), in a container with the mounts of the
# kill phase, then compare it with the pipeline's record mutants/<K>.json when that exists.
# usage: kill_split_merge.sh K TAG CPU [LIMIT]   -> $R/ksplit/m<K>_<TAG>/record.json
set -eu
K=$1; TAG=$2; CPU=$3; LIMIT=${4:-}; P=printtokens; LV=L3
R=$HOME/IT5440/mteval_repro; H=$R/$LV; X=$H/sir_mirror/x; U="$(id -u):$(id -g)"; O=$R/ksplit/m${K}_$TAG
docker run --rm --name "vietnnq-ksplit-merge-$K" --cpuset-cpus "$CPU" --memory 2g -u "$U" \
  -e T_SIDE=2 -e MAX_TO=50 -e EXTRA_CFLAGS= -e MULL_CFG=/w/scripts/mull_all.yml \
  -v "$H/sir_build:/w:ro" -v "$X/$P/source.alt/source.orig:/src:ro" -v "$X/$P/inputs:/inputs:ro" -v "$R/ksplit:$R/ksplit" \
  --entrypoint python3 dc_sqlite:latest "$R/ksplit/kill_split.py" merge "/w/pairs/${P}_xie" "$K" "$O/shard*.jsonl" "$O/record.json" \
  ${LIMIT:+--limit $LIMIT}
PIPE=$H/sir_build/pairs/${P}_xie/mutants/$K.json
if [ -s "$PIPE" ]; then
  python3 -c "
import json, sys
a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
print('record == pipeline record:', a == b, '| bytes equal:', open(sys.argv[1], 'rb').read() == open(sys.argv[2], 'rb').read())
if a != b:
    for f in sorted(set(a) | set(b)):
        if a.get(f) != b.get(f):
            x, y = a.get(f), b.get(f)
            print(' ', f, (len(x) if isinstance(x, list) else x), (len(y) if isinstance(y, list) else y))" "$O/record.json" "$PIPE"
fi
