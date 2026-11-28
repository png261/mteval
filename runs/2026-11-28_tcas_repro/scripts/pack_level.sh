#!/usr/bin/env bash
# B5: package tcas as the release did: sir_pack.py -> pack_release.py -> to_schema_v1.py (+ --check) -> tar.gz.
# Every Python step runs in the evalpy image (sir_pack.py says "runs in the evalpy image"), HOME = the level folder
# because pack_release.py reads ~/sir_build/release/tcas and ~/sir_build/out/tcas_xie/faults.  usage: pack_level.sh L1
set -eu
LV=$1
R=$HOME/IT5440/mteval_repro; H=$R/$LV; S=$R/src/factory/release_v1; PK=$R/pkg/$LV; U="$(id -u):$(id -g)"
rm -rf "$H/sir_build/release/tcas" "$PK"; mkdir -p "$PK/final"
dpy() { docker run --rm --network none -u "$U" -e HOME="$H" -v "$R:$R" -w "$S/release" --entrypoint python3 evalpy:latest "$@"; }
echo "== 1 sir_pack.py"; dpy "$S/sir/sir_pack.py" "$H/sir_build/out/tcas_xie" "$H/sir_build/release/tcas" tcas
echo "== 2 pack_release.py"; dpy pack_release.py tcas "$PK/preview"
echo "== 3 to_schema_v1.py"; dpy to_schema_v1.py "$PK/preview/mteval_tcas_v1" "$PK/final/mteval_tcas_v1"
echo "== 4 tar"; tar -czf "$PK/final/mteval_tcas_v1.tar.gz" -C "$PK/final" mteval_tcas_v1
ls -la "$PK/final"; md5sum "$PK/final/mteval_tcas_v1.tar.gz"
