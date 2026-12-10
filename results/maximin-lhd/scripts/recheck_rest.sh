#!/bin/bash
# remainder of recheck_all.sh after the interruption (one core)
cd "$(dirname "$0")/.."
L=logs/recheck
for nD in "16 51" "17 57"; do set -- $nD; s=$(date +%s); echo "n=$1 D=$2 dfs: $(nice scripts/dfs $1 $2 2>$L/dfs_n$1.err | grep RESULT) wall=$(( $(date +%s)-s ))s" >> $L/dfs.txt; done
: > $L/tests.txt
for nd in "4 5" "5 10" "6 12" "6 14"; do python3 tests/brute_count.py $nd >> $L/tests.txt 2>&1; done
for nd in "7 14" "9 21" "10 26" "10 27"; do python3 tests/orbit_test.py $nd >> $L/tests.txt 2>&1; done
echo DONE >> $L/tests.txt
