#!/usr/bin/env bash
# MTEval, SIR small tier: coverage, clean and kill for printtokens, printtokens2 (MRs of Xie et al. 2013).
# Pairs and mutant lists are pre-generated in the bundles (fixed seed): this script only runs them.
# usage:  CORES="3 4" bash run_all.sh     (two free CPU core numbers, one per program)
# Re-running the same command resumes: finished coverage lines and mutant results are kept.
# Result: output/<prog>_done.tgz + output/SUMMARY.txt + output/SHA256SUMS
set -u
BASE=$(cd "$(dirname "$0")" && pwd)
W=$BASE/work
PROGS=(printtokens printtokens2)
IMG_ID=sha256:113fd8ddc673abf59ec34b93f63c9cb8fe48612aae598f9b60b0c777f2e29175
# Docker 29 with the containerd image store reports the manifest digest instead; this manifest points to IMG_ID
IMG_MANIFEST=sha256:04d2d345775130595ffebbac654bc9c893eca1fc94770817d29a53b45ca54ec3
LOG=$BASE/run_all.log
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
die() { say "ERROR: $*"; exit 1; }

read -ra CS <<< "${CORES:-}"
[ ${#CS[@]} -eq ${#PROGS[@]} ] || die 'set CORES to two free core numbers, e.g.  CORES="3 4" bash run_all.sh'
for c in "${CS[@]}"; do
  [[ $c =~ ^[0-9]+$ ]] && [ "$c" -lt "$(nproc)" ] || die "core $c does not exist (nproc = $(nproc))"
done
command -v docker > /dev/null || die "docker not found"
docker info > /dev/null 2>&1 || die "cannot talk to docker (is your user in the docker group?)"

# 1. Docker image (the one used for every MTEval SIR run)
if ! docker image inspect dc_sqlite > /dev/null 2>&1; then
  [ -f "$BASE/dc_sqlite.tar.zst" ] || die "image dc_sqlite missing and dc_sqlite.tar.zst not in $BASE"
  command -v zstd > /dev/null || die "zstd not found (sudo apt install zstd)"
  (cd "$BASE" && sha256sum -c --quiet dc_sqlite.tar.zst.sha256) || die "dc_sqlite.tar.zst is corrupted: download it again"
  say "loading image dc_sqlite (a few minutes)"
  zstd -dc "$BASE/dc_sqlite.tar.zst" | docker load >> "$LOG" 2>&1 || die "docker load failed"
fi
id=$(docker image inspect -f '{{.Id}}' dc_sqlite)
[ "$id" = "$IMG_ID" ] || [ "$id" = "$IMG_MANIFEST" ] || die "image dc_sqlite is $id, expected $IMG_ID: remove it (docker rmi dc_sqlite) and re-run"

# 2. Bundles: check, then unpack once into work/ (never re-unpacked, so progress is kept)
(cd "$BASE" && sha256sum -c --quiet SHA256SUMS) || die "a bundle is corrupted: download it again"
mkdir -p "$W/sir_build/logs"
for p in "${PROGS[@]}"; do
  [ -d "$W/sir_build/pairs/${p}_xie" ] || { say "unpacking $p"; tar -xzf "$BASE/sir_bundle_$p.tgz" -C "$W" || die "unpack $p"; }
done

# 3. Run the programs in parallel, one core each. The bundle scripts use $HOME/sir_build and $HOME/sir_mirror,
#    so HOME points at work/ (docker keeps reading the real ~/.docker).
export DOCKER_CONFIG=${DOCKER_CONFIG:-$HOME/.docker}
declare -A PID
for i in "${!PROGS[@]}"; do
  p=${PROGS[$i]}
  say "start $p on core ${CS[$i]} (log: work/sir_build/logs/$p.txt)"
  HOME=$W SIR_CPU=${CS[$i]} bash "$W/sir_build/scripts/run_sir_prog.sh" "$p" cov clean kill >> "$W/sir_build/logs/$p.txt" 2>&1 &
  PID[$p]=$!
done
declare -A RC
for p in "${PROGS[@]}"; do wait "${PID[$p]}"; RC[$p]=$?; say "end $p rc=${RC[$p]}"; done

# 4. Check and collect
mkdir -p "$BASE/output"
{
  echo "host $(hostname)  finished $(date -Is)  cores ${CORES}  image $id"
  for p in "${PROGS[@]}"; do
    d=$W/sir_build/pairs/${p}_xie
    n_all=$(grep -o '"k":' "$d/mutants_all.json" | wc -l)
    n_done=$(find "$d/mutants" -name '*.json' 2>/dev/null | wc -l)
    ok=no; [ "${RC[$p]}" = 0 ] && [ "$n_done" = "$n_all" ] && grep -q "kill done" "$W/sir_build/logs/$p.txt" && ok=yes
    echo "$p: rc=${RC[$p]} mutants $n_done/$n_all complete=$ok"
  done
} > "$BASE/output/SUMMARY.txt"
cat "$BASE/output/SUMMARY.txt" | tee -a "$LOG"
for p in "${PROGS[@]}"; do
  tar -czf "$BASE/output/${p}_done.tgz" -C "$W" "sir_build/pairs/${p}_xie" "sir_build/logs/$p.txt"
done
(cd "$BASE/output" && sha256sum ./*_done.tgz SUMMARY.txt > SHA256SUMS)
if grep -q "complete=no" "$BASE/output/SUMMARY.txt"; then
  say "NOT COMPLETE: see output/SUMMARY.txt and the logs; re-run the same command to resume"
  exit 1
fi
say "ALL DONE: send the folder output/ back"
