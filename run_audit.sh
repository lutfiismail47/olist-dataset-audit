#!/usr/bin/env bash
# Pemakaian: ./run_audit.sh /folder/berisi/csv-olist   (butuh Python 3 + pandas, mis. di venv)
set -e
DIR="${1:?beri folder CSV sebagai argumen}"
cd "$(dirname "$0")"
for f in 0*.py; do echo; echo "################ $f"; python3 "$f" "$DIR"; done | tee hasil_audit.txt
