#!/bin/sh
# Reproduce the Tamura-Shafer order<=7 check. Run from the tamura-shafer/ folder.
# Needs: smallsemi-0.7.4 unpacked in tools/dl/, nauty 2.8.9 built in tools/nauty-src/nauty2_8_9.
set -e
NA=tools/nauty-src/nauty2_8_9; W=tools/work; mkdir -p tools/bin $W results logs
cc -O3 -pthread -o tools/bin/ts_main   scripts/ts_main.c
cc -O3 -pthread -o tools/bin/ts_stage2 scripts/ts_stage2.c
cc -O3 -I$NA   -o tools/bin/ts_exact  scripts/ts_exact.c $NA/nauty.a
cc -O3 -pthread -o tools/bin/ts_check  scripts/ts_check.c
cc -O2          -o tools/bin/ts_stats  scripts/ts_stats.c
EXP="0 0 5 24 188 1915 28634 1627672"
for n in 2 3 4 5 6 7; do
  python3 -I scripts/load_smallsemi.py tools/dl/smallsemi-0.7.4/data/data2to7/data$n.gl.gz $n $W/tables_n$n.bin
  # Program A
  tools/bin/ts_main $W/tables_n$n.bin $n $W/main_n$n 3
  tools/bin/ts_stage2 $W/tables_n$n.bin $n $W/main_n${n}_collisions.txt 3 > $W/stage2_n${n}_collisions.txt
  tools/bin/ts_exact $W/tables_n$n.bin $n $W/stage2_n${n}_collisions.txt     # exit 3 = isomorphic pair found
  # Program B (independent)
  e=$(echo $EXP | cut -d' ' -f$((n+1)))
  tools/bin/ts_check $W/tables_n$n.bin $n $W/check_n$n $e 3                  # exit 3 = isomorphic pair found
done
