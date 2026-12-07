#!/bin/bash
# scan.sh L girth pfrom pto  -> logs/scan_L<L>_g<g>.txt ; stops at first SAT
cd "$(dirname "$0")/.."
L=$1; g=$2; out=logs/scan_L${L}_g${g}.txt
for p in $(seq $3 $4); do
  s=$(date +%s); r=$(nice -n 10 ./src/${G3:-g3} $L $p $g 2>>logs/progress_L${L}_g${g}.txt); e=$(( $(date +%s)-s ))
  echo "$r" | sed "s/\$/  [${e}s]/" >> $out
  echo "$r" | grep -q '^SAT' && break
done
