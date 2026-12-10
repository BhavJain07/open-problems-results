#!/bin/bash
# usage: n18_pool.sh n D nthreads  -- runs remaining roots (not yet rc=0 in summary) via a work queue
cd "$(dirname "$0")/.."
n=$1; D=$2; P=$3; NR=45
S=logs/n18/n${n}_D${D}_summary.txt
for ((i=NR-1;i>=0;i--)); do grep -q "^root_index=$i rc=0 " $S 2>/dev/null || echo $i; done | xargs -P $P -n 1 scripts/n18_one.sh $n $D $NR
