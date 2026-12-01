#!/bin/bash
# run all orbit cubes for n=49 (no proofs), 3 in parallel
cd $(dirname $0)/..
N=$(grep -vc '^c' results/cubes49o.txt)
seq 0 $((N-1)) | xargs -P 3 -I{} bash scripts/run_cube.sh results/r49_sbs.cnf results/cubes49o.txt {} 2400 results/c49o 0
echo DONE >> results/c49o/results.txt
