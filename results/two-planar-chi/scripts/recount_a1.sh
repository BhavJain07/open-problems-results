#!/bin/bash
# Re-count slice $1 of the n=14, a=1 search and compare with the stored T_$1.g6.
cd "$(dirname "$0")/.."
i=$1
c=$(./tools/geng_prune/geng_a1 -c -d1 -D6 -u 13 31:37 $i/60 2>&1 | sed -n 's/^>Z \([0-9]*\) graphs.*/\1/p')
s=$(grep -c . results/a1/T_$i.g6)
echo "$i $c $s $([ "$c" = "$s" ] && echo OK || echo MISMATCH)" > results/a1_recount/$i.txt
