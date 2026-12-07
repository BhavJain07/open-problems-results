#!/bin/bash
# pause my background queue, run exact certificates, resume
cd $(dirname $0)/..
P=$(pgrep -f "batch52.sh|batch53c.sh|queue.sh|nauty2_8_9/geng|tools/lap opt|tools/lap q53|nauty2_8_9/multig")
kill -STOP $P
T=tools/nauty2_8_9
for vb in "7 10" "8 13" "8 14"; do set -- $vb
  nice $T/geng -cq $1 $(($1-1)):$2 | nice $T/multig -T -e$2 -q | nice tools/lap2 dump > data/dump.tmp 2>/dev/null
  nice python3 src/cert_q52b.py data/dump.tmp "D($1,$2,2) all multigraphs"; done
rm -f data/dump.tmp
kill -CONT $P
