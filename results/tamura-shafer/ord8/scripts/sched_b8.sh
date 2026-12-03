#!/bin/sh
# start B8 chunk 1a when B8 chunk 2 finishes, chunk 1b when A8 exact finishes (keeps <= 3 workers)
cd "$(dirname "$0")/.."
D=../tools/dl/smallsemi-0.7.4/data/data8
while pgrep -f "b8_inv $D work/diag_index.txt 69 318" >/dev/null; do sleep 15; done
./b8_inv $D work/diag_index.txt 17 35 work/b8_rec_1a.bin > logs/b8_inv_1a.log 2> logs/b8_inv_1a.err &
while pgrep -f "^./a8_exact" >/dev/null; do sleep 15; done
./b8_inv $D work/diag_index.txt 36 68 work/b8_rec_1b.bin > logs/b8_inv_1b.log 2> logs/b8_inv_1b.err &
wait
