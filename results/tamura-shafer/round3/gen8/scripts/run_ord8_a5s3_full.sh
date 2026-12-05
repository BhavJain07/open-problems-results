#!/bin/bash
# usage: run_ord8_a5s3_full.sh r M
# Part r/M of stratum (5,3) at order 8: generate ALL classes, brute-verify every record
# (canonicity by explicit group enumeration, table axioms, independent split recount; no dup sort --
# duplicates are impossible by construction, and are excluded by the count check against the formula).
cd "$(dirname "$0")/.."
r=$1; M=$2; tag=a5s3_full_p${r}_${M}
nice -n 10 ./bin/gen8 -n 8 -a 5 -s 3 -part $r/$M -out all 2>logs/ord8_${tag}.gen | nice -n 10 ./bin/brute verify - nodup > logs/ord8_${tag}.txt 2>&1
cat logs/ord8_${tag}.gen >> logs/ord8_${tag}.txt; rm -f logs/ord8_${tag}.gen
