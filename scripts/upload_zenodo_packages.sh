#!/usr/bin/env bash
set -e

TOKEN="FZytxR3fQi5ufD1VZmt77BRhUM7tIJdz86TQoNSpDv63CGox0VCs58ZBQk89"
BUCKET_URL="https://zenodo.org/api/files/3a67ab95-fcb7-4c7e-917c-3e96767a673f"
PKG_DIR="/home/png/mteval/dist/packages"

for pkg in cvc4.tar.gz duckdb.tar.gz z3.tar.gz sqlite.tar.gz; do
    echo "=========================================================="
    echo "[*] Uploading $pkg ($(du -h "$PKG_DIR/$pkg" | cut -f1))..."
    echo "=========================================================="
    start_time=$(date +%s)
    curl -s -S --fail --retry 3 --retry-delay 5          -H "Authorization: Bearer $TOKEN"          --upload-file "$PKG_DIR/$pkg"          "$BUCKET_URL/$pkg"
    echo ""
    end_time=$(date +%s)
    echo "[✓] Finished $pkg in $((end_time - start_time)) seconds."
done

echo "=========================================================="
echo "[✓] ALL PACKAGES UPLOADED TO ZENODO SUCCESSFULLY!"
echo "=========================================================="
