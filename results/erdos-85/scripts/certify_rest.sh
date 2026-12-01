#!/bin/bash
cd $(dirname $0)/..
( for i in 4 5 6; do bash scripts/run_cube.sh results/r49_s1b.cnf results/cubes_s1b.txt $i 7200 results/cert/s1b_noproof 0; done ) &
mkdir -p results/cert/s1ares results/cert/s1b_noproof
N=$(grep -vc '^c' results/cubes_s1a_res.txt)
for i in $(seq 0 $((N-1))); do bash scripts/run_cube.sh results/r49_s1a.cnf results/cubes_s1a_res.txt $i 3600 results/cert/s1ares 1; done
echo DONE >> results/cert/s1ares/results.txt
wait
