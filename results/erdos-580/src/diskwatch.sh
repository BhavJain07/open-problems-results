#!/bin/bash
# diskwatch.sh : keep the volume above ~4 GB free. Below LOW kB free, SIGSTOP this project's own
# worker processes; resume them once free space is back above HIGH kB.
# Only processes whose command line STARTS with one of our executables are touched (anchored
# match), plus check_avoid.py runs on this project's m >= 13 data. Never touches anything else.
LOW=${LOW:-4300000}; HIGH=${HIGH:-4700000}; D=$(cd "$(dirname "$0")/.." && pwd); stopped=0
pids() { pgrep -f "^$D/src/cegar |^$D/tools/(cadical/build/cadical|kissat/build/kissat|drat-trim/drat-trim|cake_lpr/cake_lpr) |$D/src/check_avoid.py 1[3-9] "; }
while true; do
  F=$(df -k $D | tail -1 | awk '{print $4}')
  if [ $F -lt $LOW ] && [ $stopped -eq 0 ]; then stopped=1; echo "$(date) STOP free=$F pids=$(pids | tr '\n' ' ')"; fi
  if [ $F -ge $HIGH ] && [ $stopped -eq 1 ]; then for p in $(pids); do kill -CONT $p; done; stopped=0; echo "$(date) CONT free=$F"; fi
  if [ $stopped -eq 1 ]; then for p in $(pids); do kill -STOP $p 2>/dev/null; done; fi
  sleep 10
done
