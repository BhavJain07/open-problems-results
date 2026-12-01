#!/bin/bash
# runall.sh M K : run CEGAR for all trees on M vertices, 3 parallel jobs
M=$1; K=${2:-20}; D=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p $D/runs/m$M
cat $D/runs/trees$M.txt | xargs -P ${PAR:-3} -L 1 env TLIM=${TLIM:-1e18} bash -c 'i=$0; e="$*"; '"$D"'/src/cegar '"$M $D"'/runs/base'"$M"'.cnf "$e" '"$D"'/runs/m'"$M"'/t$i.avoid '"$K"' > '"$D"'/runs/m'"$M"'/t$i.out 2> '"$D"'/runs/m'"$M"'/t$i.err; echo "$i rc=$? $(cat '"$D"'/runs/m'"$M"'/t$i.out)"' 
