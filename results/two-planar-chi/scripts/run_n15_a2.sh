#!/bin/bash
# n=15, a=2: G = K_2 v H, H 6-critical on 13 vertices, e(H) in [35,37]; T = complement of H,
# 41..43 edges, 1 <= deg <= 7, connected.  Slice $1 of 60; resumable; checks geng's own count.
cd "$(dirname "$0")/.."
i=$1; d=results/n15_a2
[ -f $d/done_$i ] && exit 0
./tools/geng_prune/geng_a2_h13 -c -d1 -D7 13 41:43 $i/60 > $d/T_$i.g6 2> $d/geng_$i.log || exit 1
c=$(sed -n 's/^>Z \([0-9]*\) graphs.*/\1/p' $d/geng_$i.log); s=$(grep -c . $d/T_$i.g6)
[ "$c" = "$s" ] || { echo "count mismatch $c $s" >> $d/geng_$i.log; exit 1; }
./tools/venv/bin/python scripts/join_post.py 2 $d/T_$i.g6 $d/res_$i.json 2> $d/post_$i.err && touch $d/done_$i
