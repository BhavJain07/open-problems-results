#!/bin/bash
# usage: run_sweep.sh group1 group2 ...   (writes logs/sweep_<group>.log)
cd "$(dirname "$0")/.."
for g in "$@"; do
  /usr/bin/time -p ./src/cayley_sweep groups/$g.tbl > logs/sweep_$g.log 2> logs/sweep_$g.err
done
