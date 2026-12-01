#!/bin/bash
# Re-solve every orbit cube with kissat emitting a binary DRAT proof, check it with drat-trim,
# record result, delete the proof (disk limit). 2 in parallel (drat-trim memory).
cd $(dirname $0)/..
mkdir -p results/proofs; : > results/proofs/results.txt
N=$(grep -vc '^c' results/cubes49o.txt)
# hardest first-ish: reverse order
seq $((N-1)) -1 0 | xargs -P 2 -I{} bash scripts/run_cube.sh results/r49_sbs.cnf results/cubes49o.txt {} 5000 results/proofs 1
echo DONE >> results/proofs/results.txt
