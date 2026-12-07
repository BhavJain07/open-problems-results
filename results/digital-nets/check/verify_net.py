"""Exact t-value of a binary digital net from a netsearch SOLUTION line.
Completes each chain with arbitrary rows (the k-th row is free: any vector outside the
span of the chain), pads to m x m matrices, and computes the t-value from the definition:
t = m - max{k : for all d_1+..+d_s = k, rows {C_j[i] : i < d_j} are linearly independent}."""
import sys, re
from itertools import combinations
def rank(vs):
    b=[]
    for v in vs:
        for x in b: v=min(v,v^x)
        if v: b.append(v)
    return len(b)
def comps(k,s):
    for bars in combinations(range(k+s-1),s-1):
        prev=-1; out=[]
        for b in bars: out.append(b-prev-1); prev=b
        out.append(k+s-2-prev); yield out
def tvalue(C,m):
    s=len(C); best=0
    for k in range(1,m+1):
        if all(rank([C[j][i] for j in range(s) for i in range(d[j])])==k for d in comps(k,s)): best=k
        else: break
    return m-best
m=int(sys.argv[1]); line=sys.stdin.read()
chains=[list(map(int,x.split(','))) for x in re.findall(r'\[([0-9,]+)\]',line)]
C=[]
for ch in chains:
    rows=list(ch)
    for v in range(1,1<<m):                       # complete to a basis greedily
        if len(rows)==m: break
        if rank(rows+[v])==len(rows)+1: rows.append(v)
    C.append(rows)
for j,M in enumerate(C): print("C_%d rows:"%(j+1), ' '.join(format(r,'0%db'%m)[::-1] for r in M))
print("s=%d m=%d  exact t-value = %d"%(len(C),m,tvalue(C,m)))
