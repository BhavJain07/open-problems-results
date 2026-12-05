#!/bin/bash
# usage: run_ord8_a5s3.sh r M [outfile]
# Part r of M of stratum (a,s) = (5,3) at order 8: counts ALL classes (gen8 stats), streams the
# split-class subset through the independent verifier (canonical, table, split, duplicates).
# With outfile, the split stream is also written to disk (tee), ~8 bytes/record.
cd "$(dirname "$0")/.."
r=$1; M=$2; out=$3; tag=a5s3_p${r}_${M}
if [ -n "$out" ]; then
  nice -n 10 ./bin/gen8 -n 8 -a 5 -s 3 -part $r/$M -out split 2>logs/ord8_${tag}.gen | tee "$out" | nice -n 10 ./bin/brute verify - > logs/ord8_${tag}.txt 2>&1
else
  nice -n 10 ./bin/gen8 -n 8 -a 5 -s 3 -part $r/$M -out split 2>logs/ord8_${tag}.gen | nice -n 10 ./bin/brute verify - > logs/ord8_${tag}.txt 2>&1
fi
cat logs/ord8_${tag}.gen >> logs/ord8_${tag}.txt; rm -f logs/ord8_${tag}.gen
