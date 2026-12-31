#!/usr/bin/env bash
# Regenerate the moment tables. Use JOBS=1 for serial execution.
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -O3 -std=c++17 -march=native -Wall -Wextra cftp.cpp -o "$work/cftp"
for k in 5 6; do
  python3 graph.py "$k" > "$work/graph$k"
done
"$work/cftp" 560005 4096 < "$work/graph5" > "$work/moments5"
export work
seq 560101 560108 | xargs -P "${JOBS:-4}" -n 1 bash -c '"$work/cftp" "$1" 16384 < "$work/graph6" > "$work/m$1"' _
cat "$work"/m5601?? > "$work/moments6"
mv "$work/moments5" moments5.txt
mv "$work/moments6" moments6.txt
