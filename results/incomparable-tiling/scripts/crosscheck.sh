#!/bin/bash
# Cross-check inc3 (no symmetry, full count) against xc3 (DLX) on all boxes w<=h<=d<=D
cd "$(dirname "$0")/.."
DMAX=${1:-7}
for d in $(seq 1 $DMAX); do for h in $(seq 1 $d); do for w in $(seq 1 $h); do
  [ $((w*h*d)) -lt 2 ] && continue
  a=$(bin/inc3 $w $h $d -p 0 | grep RESULT | sed 's/.*tilings=\([0-9]*\).*/\1/')
  s=$(bin/inc3 $w $h $d -s -v -f -p 0 | grep RESULT | sed 's/.*-> //')
  b=$(timeout 3000 bin/xc3 $w $h $d | sed 's/.*tilings=\([0-9]*\).*/\1/')
  ok=OK; [ "$a" != "$b" ] && ok=MISMATCH
  if [ "$a" != "0" ] && [ "$s" != "YES" ]; then ok=SYMMISMATCH; fi
  if [ "$a" == "0" ] && [ "$s" != "NO" ]; then ok=SYMMISMATCH; fi
  echo "$w $h $d inc3=$a xc3=$b inc3sym=$s $ok"
done; done; done
