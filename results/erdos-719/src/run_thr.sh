#!/bin/bash
# run threshold statements S(n, m_k, k), m_k = t(n) + 3(k-1) + 1, for the given k list
D=results/erdos-719
n=$1; t=$2; shift 2
for k in "$@"; do
  m=$((t + 3*(k-1) + 1))
  [ $m -gt $(( n*(n-1)*(n-2)/6 )) ] && continue
  if grep -q "^UNSAT n=$n m=$m k=$k" $D/results/thr/summary.txt 2>/dev/null; then continue; fi
  echo "start n=$n m=$m k=$k $(date)" >> $D/logs/thr_n$n.log
  $D/src/cegar2 $n $m $k $D/results/thr/n${n}_m${m}_k$k.txt 40 1 >> $D/results/thr/summary.txt 2>> $D/logs/thr_n$n.log
done
echo "DONE n=$n $(date)" >> $D/logs/thr_n$n.log
