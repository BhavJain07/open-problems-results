#!/bin/bash
cd "$(dirname "$0")"
while pgrep -f queue2.sh >/dev/null; do sleep 60; done
R=../runs; M=$R/macw
# #3 HD=7/8 cell: 0xf8c9140a at n=1024 (generic engine)
nice -n 10 ./macwgen -r 32 -p f8c9140a -n 1024 -T 3 > $M/g_f8c9140a_1024.txt
python3 macw.py $M/g_f8c9140a_1024.txt 32 9 > $M/g_f8c9140a_1024.A
# cross-check the two engines on 0x9960034c at n=2000
nice -n 10 ./macwgen -r 32 -p 9960034c -n 2000 -T 3 > $M/x_gen.txt
nice -n 10 ./macw -d 30 -f 1a3ffe2d -e 2 -n 2000 -T 3 > $M/x_orb.txt 2>/dev/null
cmp <(grep -v '^#' $M/x_gen.txt) <(grep -v '^#' $M/x_orb.txt) && echo "engines agree n=2000" > $M/crosscheck.txt || echo "ENGINES DISAGREE" > $M/crosscheck.txt
