#!/bin/bash
# Core case (s=1, every block has 2 internal edges): orbit cubes with 4 zeros, long runs, no proofs.
cd $(dirname $0)/..
for i in 19 20 21 22 23 25 26 27 28 29 32 33 34 35 36 37 38; do
  bash scripts/run_cube.sh results/r49_s1a.cnf results/cubes49o.txt $i ${TL:-5400} results/core 0
done
echo DONE >> results/core/results.txt
