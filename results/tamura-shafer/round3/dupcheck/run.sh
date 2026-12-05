#!/bin/bash
# (1) duplicate/disjointness check of stratum (5,3) over all 8 parts; (2) tscert sanity mode (-c) at order 8.
cd $(dirname $0)/..
T=/tmp/ts_dup; mkdir -p $T
for p in 0 1 2 3 4 5 6 7; do echo "$p"; done | xargs -P 2 -I{} sh -c 'nice -n 10 gen8/bin/gen8 -n 8 -a 5 -s 3 -part {}/8 -out split > /tmp/ts_dup/p{}.bin 2>/dev/null'
nice dupcheck/dupcheck $T/p*.bin > dupcheck/dup_a5s3.txt 2>&1; echo "exit=$?" >> dupcheck/dup_a5s3.txt
rm -rf $T
for st in "4 4" "5 3 0"; do set -- $st; TAG=a$1s$2${3:+_p$3}; PA=${3:+-part $3/8}
  nice -n 10 gen8/bin/gen8 -n 8 -a $1 -s $2 $PA -out split 2>/dev/null | run8/gen2ts 2>/dev/null | nice -n 10 lfc_indep/bin/tscert -q -c > /dev/null 2> dupcheck/sanity_$TAG.txt
done
echo ALL DONE >> dupcheck/dup_a5s3.txt
