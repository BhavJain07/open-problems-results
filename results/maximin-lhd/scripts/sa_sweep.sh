#!/bin/bash
# find best L2 targets with annealer for n in list; writes witnesses/sa_l2_n{n}_d{T}.txt
cd "$(dirname "$0")/.."
metric=${METRIC:-0}; mname=${MNAME:-l2}; k=${K:-3}
for n in "$@"; do
  T=$(( ${START:-n*3} ))
  while true; do
    ok=0
    for seed in ${SEEDS:-1 2 3 4}; do
      out=$(nice -n 19 scripts/sa $n $k $T $metric $seed ${ITERS:-60000000} ${T0:-100})
      if echo "$out" | head -1 | grep -q FOUND; then echo "$out" | tail -n +2 > witnesses/sa_${mname}_k${k}_n${n}_d${T}.txt; ok=1; break; fi
    done
    if [ $ok = 1 ]; then echo "n=$n T=$T found"; T=$((T+1)); else echo "n=$n T=$T fail"; break; fi
  done
done
