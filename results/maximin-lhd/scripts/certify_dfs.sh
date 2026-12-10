#!/bin/bash
# usage: certify_dfs.sh PROG n D [metric]   (PROG = dfs | dfs2)
# Runs the exhaustive search for "k=3 LHD with min distance >= D" split over 2 nice'd cores.
# Logs to logs/dfs/<PROG>_n<n>_D<D>_m<metric>_p<part>.{out,err}.  Verdict: both parts print
# "RESULT NONE" => no such design exists (given the soundness argument in RESULT.md).
cd "$(dirname "$0")/.."
P=$1; n=$2; D=$3; m=${4:-0}
cc -O3 -o scripts/$P scripts/$P.c || exit 1
extra=""; [ "$P" = dfs2 ] && extra="--facekey"
mkdir -p logs/dfs
for p in 0 1; do
  nice -n 10 /usr/bin/time -p scripts/$P $n $D $m $p 2 $extra > logs/dfs/${P}_n${n}_D${D}_m${m}_p$p.out 2> logs/dfs/${P}_n${n}_D${D}_m${m}_p$p.err &
done
wait
grep -h RESULT logs/dfs/${P}_n${n}_D${D}_m${m}_p[01].out
