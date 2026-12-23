#!/usr/bin/env bash
# Rebuild a small-tier subject from its SIR source in a clean container and compare it, cell by cell, with the published
# package (pairs, validity, per-side coverage, the Mull population, every kill/crash/timeout, the 41 seeded faults).
# Everything runs inside the factory image on a Docker volume: no host paths, no build server.
#
#   bash code/factory/release_v1/sir/rebuild_check.sh [SUBJECT] [--smoke|--full]
#
#   SUBJECT   which package to rebuild. Only tcas is scripted (default); see README.md "Not covered yet" for the others.
#   --smoke   quick test that the image and the pipeline work (a few minutes): all pairs, validity and mutants, but
#             coverage and kills on the first ${SMOKE_PAIRS:-200} pairs only, no seeded faults.
#   --full    the whole package (default; about 25 min on a native machine).
#
#   IMAGE=ghcr.io/png261/mteval-dataset-builder:v1.0 bash .../rebuild_check.sh --smoke     # pull the published image (no build)
#   PLATFORM=linux/amd64 bash .../rebuild_check.sh                                 # the release platform (emulated on arm64)
#
# Without IMAGE the image is built from ../Dockerfile. The scripts of this checkout (sir/, release/) are mounted over
# the copies inside the image, so the image only provides the toolchain.
# Downloads: tcas_2.0.tar.gz from the SIR mirror (checked against SIR_MIRROR_SHA256SUMS) and mteval_tcas_v1.tar.gz
# from Zenodo 24424157 (checked against the record's MD5). Exit 0 iff the rebuild matches the package.
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)                      # factory/release_v1
SUBJECT=tcas
SMOKE=${SMOKE:-0}
for a in "$@"; do
  case "$a" in
    --smoke) SMOKE=1 ;;
    --full) SMOKE=0 ;;
    tcas) SUBJECT=tcas ;;
    -h|--help) sed -n '2,19p' "$0"; exit 0 ;;
    *) echo "unsupported subject or option '$a': only tcas has a scripted rebuild (README.md, \"Not covered yet\")" >&2; exit 2 ;;
  esac
done
PLATFORM=${PLATFORM:-}
if [ "$SMOKE" = 1 ]; then SMOKE_PAIRS=${SMOKE_PAIRS:-200}; else SMOKE_PAIRS=0; fi
VOL=${VOL:-mteval-rebuild-$SUBJECT${PLATFORM:+-${PLATFORM//\//-}}$([ "$SMOKE" = 1 ] && echo -smoke || true)}
if [ -n "${IMAGE:-}" ]; then
  RUN_IMG=$IMAGE
  docker pull ${PLATFORM:+--platform "$PLATFORM"} "$RUN_IMG"
else
  RUN_IMG=${IMG:-mteval-dataset-builder}${PLATFORM:+-${PLATFORM##*/}}
  docker build ${PLATFORM:+--platform "$PLATFORM"} -t "$RUN_IMG" -f "$HERE/Dockerfile" "$HERE"
fi
docker volume create "$VOL" > /dev/null
docker run --rm ${PLATFORM:+--platform "$PLATFORM"} -v "$VOL:/w" \
  -v "$HERE/sir:/opt/factory/sir:ro" -v "$HERE/release:/opt/factory/release:ro" \
  -e SMOKE_PAIRS="$SMOKE_PAIRS" -e PYTHONDONTWRITEBYTECODE=1 "$RUN_IMG" bash -euo pipefail -c '
uname -m
cd /w
SIR=https://raw.githubusercontent.com/xuexuehan/Siemens-suite/4c5c26a/tcas_2.0.tar.gz
PKG=https://zenodo.org/records/24424157/files/mteval_tcas_v1.tar.gz
PKG_MD5=ffc8ec699c4b2d7501faaf983df42241
UA=mteval-rebuild-check/1.0                   # Zenodo answers 403 to the default User-Agent of curl 7.81 (Ubuntu 22.04)
if [ ! -d mirror/tcas ]; then                 # separate commands so that set -e stops on any failure
  mkdir -p mirror
  curl -fsSL --retry 5 --retry-all-errors -A "$UA" -o mirror/tcas_2.0.tar.gz "$SIR"
  grep " tcas_2.0.tar.gz$" /opt/factory/sir/SIR_MIRROR_SHA256SUMS | sed "s| tcas| mirror/tcas|" | sha256sum -c -
  tar xzf mirror/tcas_2.0.tar.gz -C mirror
fi
if [ ! -d mteval_tcas_v1 ]; then
  curl -fsSL --retry 5 --retry-all-errors -A "$UA" -o pkg.tar.gz "$PKG"
  echo "$PKG_MD5  pkg.tar.gz" | md5sum -c -
  tar xzf pkg.tar.gz
fi
[ -f mteval_tcas_v1/subject_meta.json ] || { echo "package not found in mteval_tcas_v1/" >&2; exit 1; }
cat /etc/mteval-toolchain.txt
SRC=/w/mirror/tcas/source.alt/source.orig
ln -sfn /w/mirror/tcas/versions.alt/versions.orig /vers
mkdir -p orig out && gcc -O0 -std=gnu89 -w $SRC/tcas.c -o orig/tcas
# pair generation: seed 20261123 is the one that reproduces the released pairs (the package metadata says 20261124)
[ -f out/tcas_xie/pairs.json ] || python3 /opt/factory/sir/gen_tcas_xie.py mirror/tcas/testplans.alt/universe orig/tcas out/tcas_xie 20261123
PHASES="build list cov clean kill faults"; SMOKE_FLAG=""
if [ "$SMOKE_PAIRS" != 0 ]; then PHASES="build list cov clean kill"; SMOKE_FLAG=--smoke; echo "smoke test: coverage and kills on the first $SMOKE_PAIRS pairs"; fi
for ph in $PHASES; do
  echo "=== $ph $(date +%T)"; python3 /opt/factory/sir/sir_tcas_pipeline.py $ph $SRC out/tcas_xie
done
python3 /opt/factory/release/compare_rebuild.py out/tcas_xie mteval_tcas_v1 $SMOKE_FLAG
'
