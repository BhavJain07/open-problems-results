#!/bin/bash
# Sequential Q5.3 / Q5.2(b) sweep, one core, nice.
cd $(dirname $0)/..
T=tools/nauty2_8_9
run() { # label, generator command
  echo "### $1"; eval "$2" | nice tools/lap q53 2>&1; }
# multigraph regular designs, small v
for n in 3 4 5 6 7; do for r in $(seq 2 $((2*n))); do [ $(( (n*r) % 2 )) -eq 1 ] && continue;
  run "multi r=$r n=$n" "nice $T/geng -cq $n | nice $T/multig -T -q -r$r"; done; done > data/q53_multi.txt
for r in 5 6; do for n in $(seq $((r+1)) 13); do [ $(( (n*r) % 2 )) -eq 1 ] && continue;
  run "simple r=$r n=$n" "nice $T/geng -cq -d$r -D$r $n"; done; done > data/q53_simple_r56.txt
for n in 16 18; do run "simple r=3 n=$n" "nice $T/geng -cq -d3 -D3 $n"; done > data/q53_simple_r3_big.txt
for n in 15; do run "simple r=4 n=$n" "nice $T/geng -cq -d4 -D4 $n"; done > data/q53_simple_r4_15.txt
echo done > data/batch53.done
