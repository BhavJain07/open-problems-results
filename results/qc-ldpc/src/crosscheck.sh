#!/bin/bash
# compare g3 (symmetry-reduced) with brute (no symmetry) on small cells
cd "$(dirname "$0")"
check(){ L=$1; g=$2; p=$3; a=$(./g3 $L $p $g | head -1 | cut -d' ' -f1); b=$(timeout 600 ./brute 3 $L $p $g | head -1 | cut -d' ' -f1); echo "L=$L g=$g p=$p g3=$a brute=$b $([ "$a" = "$b" ] && echo OK || echo MISMATCH)"; }
for p in $(seq 5 16); do check 4 8 $p; done
for p in $(seq 9 16); do check 5 8 $p; done
for p in $(seq 12 19); do check 6 8 $p; done
for p in $(seq 20 40); do check 4 10 $p; done
