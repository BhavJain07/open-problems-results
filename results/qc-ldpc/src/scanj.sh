#!/bin/bash
# scanj.sh J L pfrom pto -> logs/scan_J<J>_L<L>_g8.txt ; stops at first SAT
cd "$(dirname "$0")/.."
J=$1; L=$2; out=logs/scan_J${J}_L${L}_g8.txt
for p in $(seq $3 $4); do
  s=$(date +%s); r=$(nice -n 10 ./src/gj $J $L $p); e=$(( $(date +%s)-s ))
  echo "$r" | sed "s/\$/  [${e}s]/" >> $out
  echo "$r" | grep -q '^SAT' && break
done
