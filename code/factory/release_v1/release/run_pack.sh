#!/bin/bash
cd ~/chi/mteval_release
for s in tcas totinfo replace duckdb sqlite; do
  echo "== $s $(date -Is)"; nice python3 pack_release.py $s out || { echo "FAIL $s"; continue; }
  (cd out && nice tar -czf mteval_${s}_v1.tar.gz mteval_${s}_v1 && md5sum mteval_${s}_v1.tar.gz && du -h mteval_${s}_v1.tar.gz)
done
echo "== DONE $(date -Is)"
