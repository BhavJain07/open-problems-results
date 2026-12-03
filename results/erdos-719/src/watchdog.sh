#!/bin/bash
# kill my kissat run if its DRAT proof exceeds 4 GB (disk is nearly full)
F=results/erdos-719/cert/thr_n10_m91_k6_cap35.drat
while pgrep -f "kissat -q cert/thr_n10_m91_k6_cap35.cnf" > /dev/null; do
  s=$(stat -f %z $F 2>/dev/null || echo 0)
  if [ "$s" -gt 4000000000 ]; then pkill -f "kissat -q cert/thr_n10_m91_k6_cap35.cnf"; echo "killed: proof $s bytes $(date)" >> results/erdos-719/logs/watchdog.log; fi
  sleep 20
done
