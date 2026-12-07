#!/bin/bash
cd "$(dirname "$0")"
R=../runs; M=$R/macw
while [ ! -f $R/q4_done ]; do sleep 30; done
# #3 HD=7/8 family filter: (x+1)^2 * three distinct degree-10 irreducibles, 2 processes
split -n l/2 $M/fam10_candidates.txt $M/fam10_part_
nice -n 10 ./fam 1024 < $M/fam10_part_aa > $M/fam10_surv_aa.txt 2> $M/fam10_aa.log &
nice -n 10 ./fam 1024 < $M/fam10_part_ab > $M/fam10_surv_ab.txt 2> $M/fam10_ab.log &
wait
cat $M/fam10_surv_aa.txt $M/fam10_surv_ab.txt > $M/fam10_survivors.txt
# Jones weight-8 witness (partial)
nice -n 10 ./crcsearch -n 64 -p 0xd6c9e91aca649ad4 -w 8 -N 5002 -T 2 -B 64 > $R/jones_w8_partial.txt 2> $R/jones_w8_partial.log
# profile of the new HD=6 best polynomial and the listed one
for p in 0xf88c188f 0x9960034c; do for wn in 6:400 8:120 10:80; do w=${wn%%:*}; N=${wn##*:};
  nice -n 10 ./crcsearch -n 32 -p $p -w $w -N $N -T 2 >> $R/prof32_${p}.txt 2>/dev/null; done; done
echo done > $R/q5_done
