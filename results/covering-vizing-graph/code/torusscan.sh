#!/bin/bash
# scan cycles products where counting bound does not already rule out violation
for r in 2 3 4 5 6 7 8; do for m in $(seq 3 45); do for n in $(seq $m 60); do
  V=$((m*n)); [ $V -gt 1024 ] && continue
  gm=$(( (m+2*r)/(2*r+1) )); gn=$(( (n+2*r)/(2*r+1) )); K=$((gm*gn-1))
  [ $gm -lt 2 ] && continue; [ $gn -lt 2 ] && continue
  # ball size in product (upper bound 2r^2+2r+1)
  B=$((2*r*r+2*r+1)); [ $((K*B)) -lt $V ] && continue
  echo "$m $n $r $K"
done; done; done
