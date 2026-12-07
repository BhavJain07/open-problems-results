#!/bin/bash
# runs after queue1; at most 3 threads at a time; nice 10
cd "$(dirname "$0")"
while pgrep -f queue1.sh >/dev/null; do sleep 60; done
R=../runs; M=$R/macw
# #3 HD=5 cell: Zetterberg polynomial 0xd419cc15 (and beta^3 conjugate class member) at n=65537
nice -n 10 ./macw -d 32 -f a833982b -e 0 -n 65537 -T 3 > $M/z_d419cc15_65537.txt 2>> $M/log
python3 macw.py $M/z_d419cc15_65537.txt 32 7 > $M/z_d419cc15_65537.A
nice -n 10 ./macw -d 32 -f 0a7ffca1 -e 0 -n 65537 -T 3 > $M/z_853ffe50_65537.txt 2>> $M/log
python3 macw.py $M/z_853ffe50_65537.txt 32 7 > $M/z_853ffe50_65537.A
# #3 HD=6 cell: all 660 (x+1)^2 f30 polynomials at n=32770
grep -v '^#' $M/f30_candidates.txt | while read full f koop; do
  out=$M/hd6_${koop}.A
  [ -s $out ] && continue
  nice -n 10 ./macw -d 30 -f ${f#0x} -e 2 -n 32770 -T 3 > $M/tmp_hist.txt 2>> $M/log
  python3 macw.py $M/tmp_hist.txt 32 7 > $out
done
