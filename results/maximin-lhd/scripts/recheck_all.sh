#!/bin/bash
# Re-run every check sequentially on ONE core. Output: logs/recheck/
cd "$(dirname "$0")/.."
L=logs/recheck; mkdir -p $L
cc -O3 -o scripts/dfs scripts/dfs.c; cc -O3 -o scripts/dfs2 scripts/dfs2.c
OPT=(0 0 0 0 6 11 14 17 21 22 27 30 36 41 42 48 50 56)
: > $L/designs.txt
for n in $(seq 4 17); do echo "n=$n claimed=${OPT[$n]} $(python3 scripts/check_design.py designs/l2_n$n.txt)" >> $L/designs.txt; done
python3 scripts/check_design.py witnesses/sa_l2_k3_n18_d56.txt >> $L/designs.txt
for n in $(seq 4 12); do bash scripts/certify.sh $n $((OPT[$n]+1)) >> $L/lrat.txt 2>&1; done
for n in $(seq 4 15); do
  D=$((OPT[$n]+1))
  echo "n=$n D=$D dfs:  $( { /usr/bin/time -p nice scripts/dfs $n $D 2>/dev/null; } 2>&1 | grep RESULT)" >> $L/dfs.txt
  echo "n=$n D=$D dfs2-facekey: $(nice scripts/dfs2 $n $D 0 --facekey | grep RESULT)" >> $L/dfs2.txt
  [ $n -le 14 ] && echo "n=$n D=$D dfs2-refl: $(nice scripts/dfs2 $n $D 0 | grep RESULT)" >> $L/dfs2.txt
done
for n in 16 17; do D=$((OPT[$n]+1)); s=$(date +%s); echo "n=$n D=$D dfs: $(nice scripts/dfs $n $D 2>$L/dfs_n${n}.err | grep RESULT) wall=$(( $(date +%s)-s ))s" >> $L/dfs.txt; done
for nd in "4 5" "5 10" "6 12" "6 14"; do python3 tests/brute_count.py $nd >> $L/tests.txt 2>&1; done
for nd in "7 14" "9 21" "10 26" "10 27"; do python3 tests/orbit_test.py $nd >> $L/tests.txt 2>&1; done
echo DONE >> $L/tests.txt
