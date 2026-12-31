#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -O3 -march=native -std=c++17 -Wall -Wextra growth.cpp -o "$work/grow"
python3 graph.py 6 > "$work/data"
export work
seq 0 8 517 | xargs -P "${JOBS:-4}" -n 1 bash -c '
    i=$1
    j=$((i+8))
    if ((j>518)); then j=518; fi
    "$work/grow" 631000 512 "$i" "$j" < "$work/data" > "$work/row$i"
' _
echo step,vertex,rank,draws,two_extensions,max_sweeps > "$work/output"
sort -t, -k1,1n "$work"/row* >> "$work/output"
mv "$work/output" growth.csv
