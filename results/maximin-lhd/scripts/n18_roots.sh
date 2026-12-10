#!/bin/bash
# usage: n18_roots.sh n D worker nworkers deadline_epoch
# Runs dfs one root at a time (part i of 45 roots = one root), cheapest roots (highest index) first.
# Each finished root logs RESULT NONE/FOUND; unfinished roots at the deadline are recorded as TIMEOUT.
cd "$(dirname "$0")/.."
n=$1; D=$2; w=$3; nw=$4; dl=$5
R=$((n-1)); H=$((R/2)); NR=0
for ((y=0;y<=H;y++)); do for ((z=y;z<=H;z++)); do NR=$((NR+1)); done; done
mkdir -p logs/n18
for ((i=NR-1;i>=0;i--)); do
  [ $(( (NR-1-i) % nw )) -eq $w ] || continue
  grep -q "^root_index=$i rc=0 " logs/n18/n${n}_D${D}_summary.txt 2>/dev/null && continue
  left=$(( dl - $(date +%s) )); [ $left -le 0 ] && break
  timeout $left nice -n 10 scripts/dfs $n $D 0 $i $NR > logs/n18/n${n}_D${D}_r$i.out 2> logs/n18/n${n}_D${D}_r$i.err
  rc=$?; echo "root_index=$i rc=$rc $(cat logs/n18/n${n}_D${D}_r$i.err | head -1) $(grep RESULT logs/n18/n${n}_D${D}_r$i.out)" >> logs/n18/n${n}_D${D}_summary.txt
  grep -q 'RESULT FOUND' logs/n18/n${n}_D${D}_r$i.out && break
done
