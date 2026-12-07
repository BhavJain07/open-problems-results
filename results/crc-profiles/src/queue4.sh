#!/bin/bash
# at most 2 threads at a time, nice 10
cd "$(dirname "$0")"
R=../runs; M=$R/macw
# 1. #3 HD=6 cell: one polynomial per reciprocal class (reversal preserves weights)
while read full f koop rfull; do
  out=$M/hd6_${koop}.A
  [ -s $out ] && continue
  nice -n 10 ./macw -d 30 -f ${f#0x} -e 2 -n 32770 -T 2 > $M/tmp_hist.txt 2>> $M/log
  python3 macw.py $M/tmp_hist.txt 32 7 > $out
done < $M/f30_classes.txt
echo hd6done > $R/q4_stage1
# 2. NVMe weight 7
nice -n 10 ./crcsearch -n 64 -p 0xd6c9e91aca649b2c -w 7 -N 6000 -T 2 > $R/nvme_w7.txt 2> $R/nvme_w7.log
# 3. NVMe weight-8 witness below 512B codeword (partial, witness only)
nice -n 10 ./crcsearch -n 64 -p 0xd6c9e91aca649b2c -w 8 -N 4160 -T 2 -B 64 > $R/nvme_w8_partial.txt 2> $R/nvme_w8_partial.log
# 4. Jones weight 7 (Zoo: HD=8 >=1024)
nice -n 10 ./crcsearch -n 64 -p 0xd6c9e91aca649ad4 -w 7 -N 6000 -T 2 > $R/jones_w7.txt 2> $R/jones_w7.log
# 5. #3 HD=7/8 cell
nice -n 10 ./macwgen -r 32 -p f8c9140a -n 1024 -T 2 > $M/g_f8c9140a_1024.txt
python3 macw.py $M/g_f8c9140a_1024.txt 32 9 > $M/g_f8c9140a_1024.A
# 6. validations
nice -n 10 ./crcsearch -n 32 -p 0x82608edb -w 3 -N 100000 -T 2 > $R/val_crc32_w3.txt 2>/dev/null
nice -n 10 ./crcsearch -n 64 -p 0xa17870f5d4f51b49 -w 4 -N 130000 -T 2 > $R/val_ecma_w4.txt 2> $R/val_ecma_w4.log
nice -n 10 ./zech -p ad93d23594c935a9 -m e -w 6 -N 22000 -P 2 -T 2 > $R/val_jones_w6.txt 2> $R/val_jones_w6.log
nice -n 10 ./macwgen -r 32 -p 9960034c -n 2000 -T 2 > $M/x_gen.txt
nice -n 10 ./macw -d 30 -f 1a3ffe2d -e 2 -n 2000 -T 2 > $M/x_orb.txt 2>/dev/null
cmp <(grep -v '^#' $M/x_gen.txt) <(grep -v '^#' $M/x_orb.txt) && echo "engines agree n=2000" > $M/crosscheck.txt || echo "ENGINES DISAGREE" > $M/crosscheck.txt
# 7. NVMe weight 3 (bound)
nice -n 10 ./zech -p ad93d23594c93659 -m 3 -K 600000000 -T 2 > $R/nvme_w3.txt 2> $R/nvme_w3.log
echo alldone > $R/q4_done
