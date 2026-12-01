#!/bin/bash
# F31 (Tao's x*y=5x-4y+1 mod 31, no idempotents) fibred searches, 677 & not 255.
# trans+hol: automorphism lifting g->g+1 with holonomy rho (cycle type h); failing point (0,s0),
# s0 ranging over the first point of each distinct cycle length of rho.
cd "$(dirname "$0")/.."
LOG=logs/batch2b_F31.log
cases() { python3 -c "
def P(m,mx=None):
    mx=m if mx is None else mx
    if m==0: yield []; return
    for p in range(min(m,mx),0,-1):
        for r in P(m-p,p): yield [p]+r
for q in P($1):
    st=0; seen=set()
    for L in q:
        if L not in seen: seen.add(L); print(','.join(map(str,q)), st)
        st+=L"; }
for k in 6; do
  cases $k | while read h s0; do
    timeout 2000 python3 src/fib.py F31 $k --trans --hol $h --s0 $s0 --timeout 1800 >> $LOG 2>&1
  done
done
for k in 2 3; do
  timeout 4000 python3 src/fib.py F31 $k --timeout 3600 >> $LOG 2>&1
done
echo BATCH2B_DONE >> $LOG
