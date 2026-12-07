#!/bin/bash
cd "$(dirname "$0")"
R=../runs; M=$R/macw
while read k; do
  nice -n 10 ./macwgen -r 32 -p $k -n 1024 -T 2 > $M/tmp_g.txt
  echo "0x$k $(python3 macw.py $M/tmp_g.txt 32 8 | tr '\n' ' ')" >> $M/hd78_family.txt
done < $M/fam10_classes.txt
# ECMA upper-bound witnesses (partial runs; witness only)
nice -n 10 ./crcsearch -n 64 -p 0xa17870f5d4f51b49 -w 8 -N 3000 -T 2 -B 256 > $R/ecma_w8_partial.txt 2> $R/ecma_w8_partial.log
nice -n 10 ./crcsearch -n 64 -p 0xa17870f5d4f51b49 -w 10 -N 1000 -T 2 -B 256 > $R/ecma_w10_partial.txt 2> $R/ecma_w10_partial.log
echo done > $R/q6_done
