#!/bin/bash
# pipeline.sh M I : CEGAR + full dual certification for one tree, then gzip the clause file.
M=$1; I=$2; K=${K:-1000}
D=$(cd "$(dirname "$0")/.." && pwd); W=$D/runs/m$M; mkdir -p $W
# one worker per tree: atomic lock dir; skip trees already started/done by another worker
mkdir $W/lock$I 2>/dev/null || exit 0
E=$(grep "^$I " $D/runs/trees$M.txt | cut -d' ' -f2-)
TLIM=${TLIM:-1e18} $D/src/cegar $M $D/runs/base$M.cnf "$E" $W/t$I.avoid $K > $W/t$I.out 2> $W/t$I.err
RC=$?
echo "$I rc=$RC $(cat $W/t$I.out)" >> $D/runs/m$M.log
if [ $RC -eq 20 ]; then
  # disk guard: wait until >= 3 GB free on the volume before writing proofs
  while [ $(df -k $D | tail -1 | awk '{print $4}') -lt 3000000 ]; do sleep 60; done
  CAKE_HEAP=${CAKE_HEAP:-1000} DT_TLIM=${DT_TLIM:-7200} $D/src/certify.sh $M $I >> $D/runs/cert_m$M.jsonl
  gzip -9 -f $W/t$I.avoid
fi
