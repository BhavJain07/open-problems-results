#!/bin/bash
# usage: run_sat.sh r listA i listB j tag   (run sequentially, niced)
T=results/folkman-5v/tools
R=$1; A=$2; I=$3; B=$4; J=$5; TAG=$6; W=/tmp/recheck_cvg/work; mkdir -p $W
gA=$(sed -n "$((I+1))p" $A | awk '{print $2}'); gB=$(sed -n "$((J+1))p" $B | awk '{print $2}'); K=$((gA*gB-1))
info=$(nice -n 19 python3 -I /tmp/recheck_cvg/mkcnf.py $R $A $I $B $J $K $W/$TAG.cnf)
s=$(date +%s)
nice -n 19 $T/cadical -q -t 1500 --lrat=true --binary=false $W/$TAG.cnf $W/$TAG.lrat > $W/$TAG.sol 2>&1; st=$?
t1=$(( $(date +%s)-s ))
if [ $st -eq 20 ]; then
  s=$(date +%s); chk=$(nice -n 19 $T/cake_lpr $W/$TAG.cnf $W/$TAG.lrat 2>&1 | tail -1); t2=$(( $(date +%s)-s ))
else chk="cadical status $st"; t2=0; fi
echo "$TAG r=$R $(basename $A)[$I] x $(basename $B)[$J] gammas=$gA,$gB K=$K | $info | solve ${t1}s exit=$st | cake_lpr: $chk (${t2}s) | proof $(du -h $W/$TAG.lrat 2>/dev/null | cut -f1)"
rm -f $W/$TAG.lrat
