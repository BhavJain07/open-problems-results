#!/bin/bash
# usage: check_stratum.sh A S [PART NPARTS]  -> runs gen8 (split classes) into BOTH certifiers, no disk
cd $(dirname $0)/..
A=$1; S=$2; P=${3:-}; NP=${4:-}
TAG=a${A}s${S}${P:+_p$P}
PARTARG=${P:+-part $P/$NP}
mkdir -p run8/logs
( gen8/bin/gen8 -n 8 -a $A -s $S $PARTARG -out split | gen8/bin/lfc3_stream - > run8/logs/lfc3_$TAG.txt 2>&1 ) &
( gen8/bin/gen8 -n 8 -a $A -s $S $PARTARG -out split | run8/gen2ts 2>run8/logs/conv_$TAG.txt | lfc_indep/bin/tscert -q 2>run8/logs/tscert_sum_$TAG.txt \
  | awk '{c[$2]++} $2=="RESIDUAL"||$2=="NOT3NIL"||$2=="CERTIFIED-by-Cor5"||$1=="SUMMARY"||$1=="CUMULATIVE"||$1=="TIME"{print} END{for(k in c) print "COUNT",k,c[k]}' > run8/logs/tscert_$TAG.txt ) &
wait
echo "$(date) done $TAG"
