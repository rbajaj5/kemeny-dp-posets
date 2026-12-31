#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python3 window_ntt.py > "$work/window_coefficients.csv"
mv "$work/window_coefficients.csv" .
g++ -O3 -march=native -std=c++17 -Wall -Wextra tails.cpp -o "$work/tails"
python3 graph.py 6 > "$work/graph"
for side in lower upper; do
    "$work/tails" 2048 "$side" < "$work/graph" > "$work/$side.csv"
    mv "$work/$side.csv" .
done
bash sample.sh
bash growth.sh
python3 compare.py
python3 -m unittest discover -p 'check_*.py' -v
