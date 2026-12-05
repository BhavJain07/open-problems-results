#!/bin/bash
# Re-certify the two n=46 SAT instances with a VERIFIED checker: CaDiCaL --lrat (text) -> cake_lpr.
# Proofs are written to /tmp, checked, hashed, then deleted (disk). Results -> results/cert46/cake_lpr.txt
cd $(dirname $0)/..
CAKE=../erdos-580/tools/cake_lpr/cake_lpr; CAD=tools/cadical/build/cadical
OUT=results/cert46/cake_lpr.txt; : > $OUT
for f in n46_t2 n46v2s; do
  P=/tmp/e85_$f.lrat; t0=$(date +%s)
  $CAD -q --lrat=true --binary=false results/$f.cnf $P; ex=$?; t1=$(date +%s)
  sz=$(du -k $P | cut -f1); h=$(shasum -a 256 $P | cut -c1-64)
  chk=$($CAKE results/$f.cnf $P 2>&1 | tail -1); t2=$(date +%s)
  echo "$f cnf_sha256=$(shasum -a 256 results/$f.cnf | cut -c1-64) cadical_exit=$ex solve=$((t1-t0))s lrat=${sz}KB lrat_sha256=$h cake_lpr=[$chk] check=$((t2-t1))s" >> $OUT
  rm -f $P
done
echo DONE >> $OUT
