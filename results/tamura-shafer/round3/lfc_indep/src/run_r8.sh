#!/bin/bash
# order-8 labelled random samples per stratum (a |N| s count seed); 1 core, niced
cd "$(dirname "$0")/.."
while read a N s cnt seed; do
  f=r8_$a$N$s
  nice -n 10 bin/randgen 8 $a $s $cnt $seed > data/$f.bin 2>/dev/null
  nice -n 10 bin/tscert -q data/$f.bin > logs/$f.out 2> logs/$f.sum
  echo "== ($a,$N,$s) sample=$cnt seed=$seed"; grep -E "SUMM|TIME" logs/$f.sum
done <<LIST
3 5 4 2000 21
3 5 3 5000 22
3 5 5 1000 23
2 6 2 200 29
2 6 3 2000 24
2 6 4 2000 25
2 6 5 2000 26
4 4 2 20000 30
4 4 3 50000 27
4 4 4 50000 28
LIST
