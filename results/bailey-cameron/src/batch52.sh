#!/bin/bash
# Q5.2 table: A/D/E optima over ALL connected loopless multigraphs D(v,b,2) and Q5.2 flags.
cd $(dirname $0)/..
T=tools/nauty2_8_9
for v in 4 5 6 7; do for b in $(seq $((v-1)) $((v*(v-1)/2 + 2))); do
  echo "### v=$v b=$b"; nice $T/geng -cq $v $((v-1)):$b | nice $T/multig -T -e$b -q | nice tools/lap opt 2>&1; done; done
for b in $(seq 7 17); do v=8;
  echo "### v=$v b=$b"; nice $T/geng -cq $v $((v-1)):$b | nice $T/multig -T -e$b -q | nice tools/lap opt 2>&1; done
# simple graphs only (binary designs) v=9,10 all b
for v in 9 10; do for b in $(seq $((v-1)) $((v*(v-1)/2))); do
  echo "### simple v=$v b=$b"; nice $T/geng -cq $v $b:$b | nice tools/lap opt 2>&1; done; done
