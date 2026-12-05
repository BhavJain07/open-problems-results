#!/bin/bash
# Rebuild everything and rerun the validation (1 core, niced). ~1 minute.
set -e
cd "$(dirname "$0")/.."
W=../../audit/work            # decoded Smallsemi tables + self-duality flags (audit round 1)
cc -O2 -Wall -o bin/tscert     src/tscert.c
cc -O2 -Wall -o bin/tscert_ref src/tscert_ref.c
cc -O2 -Wall -o bin/lib2stream src/lib2stream.c
cc -O2 -Wall -o bin/randgen    src/randgen.c
for n in 2 3 4 5 6 7; do
  nice -n 10 bin/lib2stream $n $W/au_n$n.tables $W/au_n$n.sd data/nil3_n$n.bin data/nil3_n$n.map
  nice -n 10 bin/tscert -c -q data/nil3_n$n.bin > logs/lib_n$n.txt 2> logs/lib_n$n.sum
  nice -n 10 bin/tscert_ref -q data/nil3_n$n.bin > /tmp/tscert_ref_n$n.txt 2>/dev/null
  echo "== n=$n"; cat logs/lib_n$n.sum
  # fast and reference implementations must agree record by record (modulo the SETTLED tag)
  sed 's/ \[SETTLED[^]]*\]//; s/ \[OPEN[^]]*\]//' logs/lib_n$n.txt | cmp - /tmp/tscert_ref_n$n.txt && echo "fast == reference (n=$n)"
done
