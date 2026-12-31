#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -O3 -std=c++17 all_ideals.cpp -o "$tmp/gen"
g++ -O3 -std=c++17 count_check.cpp -o "$tmp/count"
test "$("$tmp/count")" = 29126211377
for mode in uniform weighted; do
    "$tmp/gen" 5 "$mode" > "results/all_ideals_s5_$mode.csv"
done
python3 polynomial.py
python3 -m unittest discover -s tests -v
python3 benchmark.py
python3 landmarks.py
python3 sample_demo.py
python3 larger_sample.py
python3 recheck.py
python3 validate.py
