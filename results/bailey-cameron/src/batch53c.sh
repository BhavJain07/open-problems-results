#!/bin/bash
# Counterexample hunt for Q5.3 among high-girth regular graphs (the lex-earliest graph always has maximum girth,
# so restricting to girth >= g still contains it whenever such graphs exist).
cd $(dirname $0)/..
T=tools/nauty2_8_9
while [ ! -f data/batch53b.done ]; do sleep 30; done
run() { echo "### $1"; eval "$2" | nice tools/lap q53 2>&1; }
for n in 20 22 24; do run "cubic girth>=5 n=$n" "nice $T/geng -cq -tf -d3 -D3 $n"; done
for n in 16 17 18 19 20; do run "quartic girth>=4 n=$n" "nice $T/geng -cq -t -d4 -D4 $n"; done
for n in 14 16 18; do run "5-reg girth>=4 n=$n" "nice $T/geng -cq -t -d5 -D5 $n"; done
echo done > data/batch53c.done
