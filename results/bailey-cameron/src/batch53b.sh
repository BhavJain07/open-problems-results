#!/bin/bash
cd $(dirname $0)/..
T=tools/nauty2_8_9

run() { echo "### $1"; eval "$2" | nice tools/lap q53 2>&1; }
# dense regular designs: complements of s-regular graphs (s = n-1-r), complement may be disconnected
for s in 2 3; do for n in $(seq 8 16); do [ $(( (n*s) % 2 )) -eq 1 ] && continue; r=$((n-1-s));
  run "dense r=$r n=$n (complement of $s-regular)" "nice $T/geng -q -d$s -D$s $n | nice $T/complg -q"; done; done > data/q53_dense.txt
for n in 13 14; do run "simple r=5 n=$n" "nice $T/geng -cq -d5 -D5 $n"; done > data/q53_simple_r5_big.txt
run "simple r=3 n=20" "nice $T/geng -cq -d3 -D3 20" > data/q53_simple_r3_20.txt
run "simple r=4 n=16" "nice $T/geng -cq -d4 -D4 16" > data/q53_simple_r4_16.txt
echo done > data/batch53b.done
