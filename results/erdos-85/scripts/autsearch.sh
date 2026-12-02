#!/bin/bash
# witness lottery: n k p:f timelimit
cd $(dirname $0)/..; mkdir -p results/aut
n=$1; k=$2; a=$3; TL=$4; tag=${n}_${a/:/-}
tools/venv/bin/python scripts/gen.py $n $k --aut $a -o /tmp/e85a_$tag.cnf
s=$(date +%s); tools/kissat/build/kissat -q --time=$TL /tmp/e85a_$tag.cnf > /tmp/e85a_$tag.out; r=$?
echo "$n $k aut=$a exit=$r $(( $(date +%s)-s ))s" >> results/aut/summary.txt
if [ $r = 10 ]; then python3 scripts/model2graph.py $n /tmp/e85a_$tag.out > results/aut/G_$tag.txt; python3 scripts/verify.py results/aut/G_$tag.txt >> results/aut/summary.txt; fi
rm -f /tmp/e85a_$tag.cnf /tmp/e85a_$tag.out
