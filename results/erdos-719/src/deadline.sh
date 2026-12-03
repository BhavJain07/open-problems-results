#!/bin/bash
# stop the three n=10 runs started by this task at 16:00 local time on 2026-12-03 (CPU budget on a loaded machine)
D=results/erdos-719
until [ "$(date +%H%M)" -ge 1600 ]; do
  pgrep -f "src/cegar2 10 88 5|src/cegar2b 10 88 5|kissat -q --no-binary cert/thr_n10_m91_k6" > /dev/null || exit 0
  sleep 60
done
pkill -f "src/cegar2 10 88 5"; pkill -f "src/cegar2b 10 88 5"; pkill -f "kissat -q --no-binary cert/thr_n10_m91_k6"
echo "deadline reached, n=10 runs stopped $(date)" >> $D/logs/deadline.log
