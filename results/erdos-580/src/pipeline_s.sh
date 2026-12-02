#!/bin/bash
# pipeline_s.sh M I : streaming pipeline (m >= 13). CEGAR writes its clause file straight into
# gzip (runs/m<M>/t<I>.avoid.gz, the kept reference copy); then certify_s.sh streams everything.
# K (clauses per round) is logged per tree in runs/m<M>.log and in the cert row.
M=$1; I=$2; K=${K:-5000}
D=$(cd "$(dirname "$0")/.." && pwd); W=$D/runs/m$M; mkdir -p $W
mkdir $W/lock$I 2>/dev/null || exit 0      # one worker per tree
E=$(grep "^$I " $D/runs/trees$M.txt | cut -d' ' -f2-)
FF=$(mktemp -u /tmp/e580av.XXXXXX); mkfifo $FF
gzip -9 -c < $FF > $W/t$I.avoid.gz & GP=$!
TLIM=${TLIM:-1e18} $D/src/cegar $M $D/runs/base$M.cnf "$E" $FF $K > $W/t$I.out 2> $W/t$I.err
RC=$?; wait $GP; rm -f $FF
echo "$I rc=$RC K=$K $(cat $W/t$I.out)" >> $D/runs/m$M.log
if [ $RC -eq 20 ]; then
  K=$K CAKE_HEAP=${CAKE_HEAP:-1000} DT_TLIM=${DT_TLIM:-7200} $D/src/certify_s.sh $M $I >> $D/runs/cert_m$M.jsonl
fi
