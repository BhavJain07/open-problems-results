#!/bin/bash
# sequential annealing runs, real targets T=t(n); results appended to results/anneal.log
D=results/erdos-719
for spec in "10 75" "11 102" "12 136" "13 174" "14 220"; do
  set -- $spec
  for seed in 1; do
    start=$(( seed % 2 ))
    echo "== n=$1 T=$2 seed=$seed start=$start $(date)" >> $D/results/anneal.log
    $D/src/anneal $1 $2 600 $seed $start 0.3 >> $D/results/anneal.log 2>> $D/logs/anneal_n$1.err
  done
done
echo "ALLDONE $(date)" >> $D/results/anneal.log
