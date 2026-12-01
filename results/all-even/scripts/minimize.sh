#!/bin/bash
# usage: minimize.sh GROUP K START_MAX TIMEOUT  -> descending search for smallest spanning LAE set
g=$1; k=$2; K=$3; to=$4
while true; do
  out=results/min_${g}_k${k}_le${K}.txt
  echo "== group $g box [-$k,$k]^3 maxsize $K"
  timeout $to .venv/bin/python scripts/ae3.py --box $k $k $k --center --group $g --mode lae --spanning --maxsize $K --out $out 2>&1 | grep -E "solve|^[0-9]+ \[" | cut -c1-90
  if [ -s $out.stream ]; then
    s=$(head -1 $out.stream | wc -w | tr -d ' ')
    echo "found size $s"
    K=$((s-2))
  else
    echo "no solution (UNSAT or timeout) for maxsize $K"; break
  fi
done
