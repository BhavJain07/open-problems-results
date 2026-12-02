#!/bin/bash
# Job queue, 3 parallel workers. Outputs in results/ext2/.
#  phase A: main search, chunks of 1e10 from 1e10 to 2e11 (cover2 = MR, check2 = BPSW)
#  phase B: "H1" mode (prime t, prime n) on [0,1e10] in chunks of 2e9, both programs
#  phase C: main search continued from 2e11 upward (stopped manually when time runs out)
cd "$(dirname "$0")/.."
{
for k in $(seq 1 19); do lo=$((k*10000000000)); hi=$(((k+1)*10000000000)); echo "cover $lo $hi main"; echo "check $lo $hi main"; done
for k in 0 1 2 3 4; do lo=$((k*2000000000)); hi=$(((k+1)*2000000000)); echo "cover $lo $hi p7"; echo "check $lo $hi p7"; done
for k in $(seq 20 99); do lo=$((k*10000000000)); hi=$(((k+1)*10000000000)); echo "cover $lo $hi main"; echo "check $lo $hi main"; done
} | xargs -P 3 -L 1 bash -c '
  kind=$0; lo=$1; hi=$2; mode=$3; tag=${mode}_$(printf "%04d" $((lo/1000000000)))
  D=results/ext2
  if [ "$kind" = cover ]; then
    if [ "$mode" = p7 ]; then ./src/cover2 $lo $hi $D/list_$tag.txt p7 > $D/cover_$tag.tmp
    else ./src/cover2 $lo $hi $D/list_$tag.txt > $D/cover_$tag.tmp; fi
    mv $D/cover_$tag.tmp $D/cover_$tag.out
  else
    if [ "$mode" = p7 ]; then ./src/check2 $lo $hi p7 > $D/check_$tag.tmp
    else ./src/check2 $lo $hi > $D/check_$tag.tmp; fi
    mv $D/check_$tag.tmp $D/check_$tag.out
  fi'
