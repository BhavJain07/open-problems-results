#!/bin/bash
# n=14, a=1: run slice $1 of 60 (resumable: skips finished slices).
cd "$(dirname "$0")/.."
i=$1; d=results/a1
[ -f $d/done_$i ] && exit 0
./tools/geng_prune/geng_a1 -c -d1 -D6 -q 13 31:37 $i/60 > $d/T_$i.g6 2> $d/geng_$i.log
./tools/venv/bin/python scripts/a1_post.py $d/T_$i.g6 $d/res_$i.json 2> $d/post_$i.err && touch $d/done_$i
