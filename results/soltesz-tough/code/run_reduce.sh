#!/bin/sh
# usage: run_reduce.sh nlist seed  -> runs descent over all (s,w) with s/w<=1/2, s+w<=n
for n in $1; do
  if [ $n -le 14 ]; then T=4000; elif [ $n -le 17 ]; then T=1000; elif [ $n -le 20 ]; then T=150; else T=40; fi
  for s in 1 2 3 4 5 6 7; do w=$((2*s)); while [ $((s+w)) -le $n ]; do
     ./reduce $n $s $w $T $2$n$s$w
     w=$((w+1)); done; done
done
