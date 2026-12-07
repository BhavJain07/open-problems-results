#!/bin/bash
# usage: run_cell.sh t m s [netsearch flags]
D=$(cd "$(dirname "$0")/.." && pwd)
t=$1; m=$2; s=$3; shift 3
f=$D/runs/cfg_${t}_${m}_${s}.txt
[ -s "$f" ] || nice -n 10 python3 "$D/src/level0.py" $t $m $s > "$f"
nice -n 10 "$D/src/netsearch" "$@" < "$f"
