#!/bin/bash
# Cyclic chromatic number (= chi of the 2-planar face-clique graph) of all
# 3-connected plane graphs with maximum face size <= 5, by order n.
cd "$(dirname "$0")/.."
for n in "$@"; do
  echo "n=$n start $(date)" >> logs/f5.log
  ./tools/plantri -pc3 -f5 $n 2>> logs/f5.log | ./tools/kcol pc 7 > results/f5c3_n${n}_bad.txt 2>> logs/f5.log
  echo "n=$n end $(date)" >> logs/f5.log
done
