#!/bin/bash
# usage: n18_one.sh n D NR i  -- one root of the canonical search
cd "$(dirname "$0")/.."
n=$1; D=$2; NR=$3; i=$4; b=logs/n18/n${n}_D${D}_r$i
/usr/bin/time -p nice -n 15 scripts/dfs $n $D 0 $i $NR > $b.out 2> $b.err; rc=$?
echo "root_index=$i rc=$rc $(head -1 $b.err) $(grep RESULT $b.out) cpu_$(grep user $b.err)" >> logs/n18/n${n}_D${D}_summary.txt
