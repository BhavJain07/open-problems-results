#!/bin/bash
# gj (generic J) vs g3 (geometric, canonical) vs g3 NOCANON, J=3 girth 8
cd "$(dirname "$0")"
for L in 4 5 6 7 8; do for p in $(seq $((2*L-1)) $((L*L/2+L+3))); do
 a=$(./gj 3 $L $p|head -1|cut -d' ' -f1); b=$(./g3 $L $p 8|head -1|cut -d' ' -f1); c=$(NOCANON=1 ./g3 $L $p 8|head -1|cut -d' ' -f1)
 if [ "$a" = "$b" ] && [ "$b" = "$c" ]; then echo "L=$L p=$p $a OK"; else echo "L=$L p=$p gj=$a g3=$b nocanon=$c MISMATCH"; fi
done; done
