#!/bin/bash
# Proof-producing runs for the reduction: s>=3 case and s=1 cases (b) and (a)-residual.
cd $(dirname $0)/..
O=results/cert; mkdir -p $O; : >> $O/complement.txt
for pair in "r49_s1b.cnf cubes_s1b.txt" "r49_s1a.cnf cubes_s1a_all.txt"; do
  set -- $pair; bash scripts/complement_check.sh results/$1 results/$2 $O/complement.txt
done
{ N=$(grep -vc '^c' results/cubes49_s3.txt); for i in $(seq 0 $((N-1))); do echo "r49_s3.cnf cubes49_s3.txt $i s3"; done
  N=$(grep -vc '^c' results/cubes_s1b.txt); for i in $(seq 0 $((N-1))); do echo "r49_s1b.cnf cubes_s1b.txt $i s1b"; done
  N=$(grep -vc '^c' results/cubes_s1a_res.txt); for i in $(seq 0 $((N-1))); do echo "r49_s1a.cnf cubes_s1a_res.txt $i s1ares"; done
} | xargs -P 2 -L 1 bash -c 'mkdir -p results/cert/$3; bash scripts/run_cube.sh results/$0 results/$1 $2 3600 results/cert/$3 1'
echo DONE > $O/DONE
