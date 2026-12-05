#!/bin/bash
# usage: run_ord8_stratum.sh a s [part r/M]  -- generate all classes of stratum (a,s) at order 8,
# stream them through the independent verifier; log to logs/ord8_a{a}s{s}[_pr_M].txt
cd "$(dirname "$0")/.."
a=$1; s=$2; part=${3:-0/1}; tag=a${a}s${s}; [ "$part" != "0/1" ] && tag=${tag}_p${part/\//_}
{ nice -n 10 ./bin/gen8 -n 8 -a $a -s $s -part $part -out all 2>logs/ord8_${tag}.gen | nice -n 10 ./bin/brute verify - ; cat logs/ord8_${tag}.gen; } > logs/ord8_${tag}.txt 2>&1
rm -f logs/ord8_${tag}.gen
