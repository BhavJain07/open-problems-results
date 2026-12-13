#!/bin/bash
# positive control: with K = gamma(G)gamma(H) the CNF must be SAT; verify the witness by direct distance check
T=results/folkman-5v/tools; W=/tmp/recheck_cvg/work; mkdir -p $W
R=$1; A=$2; I=$3; B=$4; J=$5; TAG=$6
gA=$(sed -n "$((I+1))p" $A | awk '{print $2}'); gB=$(sed -n "$((J+1))p" $B | awk '{print $2}'); K=$((gA*gB))
nice -n 19 python3 -I /tmp/recheck_cvg/mkcnf.py $R $A $I $B $J $K $W/$TAG.pos.cnf >/dev/null
nice -n 19 $T/cadical -q -t 1500 $W/$TAG.pos.cnf > $W/$TAG.pos.sol; st=$?
nice -n 19 python3 -I - "$R" "$A" "$I" "$B" "$J" "$K" "$W/$TAG.pos.sol" <<'PY'
import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]
r,A,i,B,j,K,sol=sys.argv[1:8]; r=int(r);K=int(K)
exec(open('/tmp/recheck_cvg/mkcnf.py').read().split("if sys.argv[1]=='check'")[0])
G=load(A)[int(i)];H=load(B)[int(j)]; DG=apsp(G[0],G[3]); DH=apsp(H[0],H[3]); n=H[0]
lits=[int(x) for l in open(sol) if l.startswith('v') for x in l.split()[1:]]
cent=[((v-1)//n,(v-1)%n) for v in lits if 0<v<=G[0]*n]
ok=len(cent)<=K and all(any(DG[x][a]+DH[y][b]<=r for x,y in cent) for a in range(G[0]) for b in range(n))
print(f"{sys.argv[1]} pos-control K={K} centres={len(cent)} witness_ok={ok}")
PY
echo "exit=$st"
