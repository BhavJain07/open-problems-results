#!/bin/bash
# usage: run_cube.sh base.cnf cubes.txt idx timelimit outdir [proof]
# builds base+cube CNF, runs kissat; if proof=1 writes DRAT and checks it with drat-trim, then deletes it.
BASE=$1; CUBES=$2; I=$3; TL=$4; OUT=$5; PROOF=${6:-0}
D=$(cd $(dirname $0)/..; pwd)
C=$(sed -n "$((I+1))p" $CUBES); NL=$(echo $C | wc -w); NL=$((NL-1))
T=$(mktemp -d /tmp/e85c.XXXX)
hdr=$(grep -m1 '^p cnf' $BASE); nv=$(echo $hdr | awk '{print $3}'); nc=$(echo $hdr | awk '{print $4}')
{ echo "p cnf $nv $((nc+NL))"; grep -v '^[pc]' $BASE; for l in $(echo $C); do [ "$l" != 0 ] && echo "$l 0"; done; } > $T/f.cnf
s=$(date +%s)
if [ "$PROOF" = 2 ]; then
  # streaming: proof goes through a FIFO straight into drat-trim (no disk use)
  mkfifo $T/p.drat
  ( $D/tools/drat-trim/drat-trim $T/f.cnf $T/p.drat -t 40000 > $T/chk 2>&1 ) &
  cpid=$!
  $D/tools/kissat/build/kissat -q --time=$TL $T/f.cnf $T/p.drat > $T/out; r=$?
  cs=$(date +%s); wait $cpid
elif [ "$PROOF" = 1 ]; then
  $D/tools/kissat/build/kissat -q --time=$TL $T/f.cnf $T/p.drat > $T/out; r=$?
else
  $D/tools/kissat/build/kissat -q --time=$TL $T/f.cnf > $T/out; r=$?
fi
e=$(( $(date +%s)-s ))
chk=""
if [ $r = 20 ] && [ "$PROOF" = 2 ]; then
  if tr -d "\r" < $T/chk | grep -q "^s VERIFIED"; then chk="VERIFIED(stream)"; else chk="NOTVERIFIED"; fi
  chk="$chk check_after_solve=$(( $(date +%s)-cs ))s"
fi
if [ $r = 20 ] && [ "$PROOF" = 1 ]; then
  ps=$(du -k $T/p.drat | cut -f1); cs=$(date +%s)
  $D/tools/drat-trim/drat-trim $T/f.cnf $T/p.drat -t 20000 > $T/chk 2>&1; grep -E "^c (verification time|[0-9]+ of [0-9]+ (clauses|lemmas))" $T/chk | tr "\n" " " > $T/chkinfo
  if tr -d "\r" < $T/chk | grep -q "^s VERIFIED"; then chk="VERIFIED(${ps}KB)"; else chk="NOTVERIFIED"; fi
  chk="$chk check=$(( $(date +%s)-cs ))s"
fi
if [ $r = 10 ]; then cp $T/out $OUT/sat_$I.out; fi
echo "$I $r ${e}s $chk" >> $OUT/results.txt
[ -n "$KEEP" ] || rm -rf $T; [ -n "$KEEP" ] && echo $T
