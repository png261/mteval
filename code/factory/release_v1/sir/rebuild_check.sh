#!/usr/bin/env bash
# Rebuild tcas from its SIR source in a clean container and compare it, cell by cell, with the published package
# (pairs, validity, per-side coverage, the Mull population, every kill/crash/timeout, the 41 seeded faults).
# Everything runs inside the factory image (../Dockerfile) on a Docker volume: no host paths, no build server.
#
#   bash code/factory/release_v1/sir/rebuild_check.sh                              # native platform
#   PLATFORM=linux/amd64 bash code/factory/release_v1/sir/rebuild_check.sh         # the release platform (emulated on arm64)
#
# Downloads: tcas_2.0.tar.gz from the SIR mirror (checked against SIR_MIRROR_SHA256SUMS) and mteval_tcas_v1.tar.gz
# from Zenodo 24424157 (checked against the record's MD5). Exit 0 iff the rebuild matches the package.
# Only tcas is scripted: the other SIR programs use sir_gen.py + sir_pipeline.py with the same image (see README).
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)                      # factory/release_v1
IMG=${IMG:-mteval-factory}
PLATFORM=${PLATFORM:-}
VOL=${VOL:-mteval-rebuild-tcas${PLATFORM:+-${PLATFORM//\//-}}}
docker build ${PLATFORM:+--platform "$PLATFORM"} -t "$IMG${PLATFORM:+-${PLATFORM##*/}}" -f "$HERE/Dockerfile" "$HERE"
docker volume create "$VOL" > /dev/null
docker run --rm ${PLATFORM:+--platform "$PLATFORM"} -v "$VOL:/w" "$IMG${PLATFORM:+-${PLATFORM##*/}}" bash -euo pipefail -c '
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
for ph in build list cov clean kill faults; do
  echo "=== $ph $(date +%T)"; python3 /opt/factory/sir/sir_tcas_pipeline.py $ph $SRC out/tcas_xie
done
python3 /opt/factory/release/compare_rebuild.py out/tcas_xie mteval_tcas_v1
'
