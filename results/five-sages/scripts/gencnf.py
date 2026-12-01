"""CNF for 5R{K}E (or S sages), with options.
usage: gencnf.py S K out.cnf [--groups all|end|int] [--amo] [--prec]
Vars: X[v][c] one-hot symbol of view v.  Y[r][M] multiset indicator of row r.
"""
import sys, itertools, json
from common import *
S=int(sys.argv[1]); K=int(sys.argv[2]); out=sys.argv[3]
opts=sys.argv[4:]
gsel='all'
if '--groups' in opts: gsel=opts[opts.index('--groups')+1]
vs=all_views(S); R=rows(S); G=groups(S)
nv=0; cl=[]
def new():
    global nv; nv+=1; return nv
X={v:[new() for c in range(K)] for v in vs}
for v in vs:
    cl.append(X[v][:])
    for a,b in itertools.combinations(X[v],2): cl.append([-a,-b])
def isend(v): return v[1] is None or v[2] is None
sel=[v for v in vs if gsel=='all' or (gsel=='end' and isend(v)) or (gsel=='int' and not isend(v))]
used=set(r for v in sel for r in G[v])
Ms=sorted({tuple(sorted(t)) for t in itertools.product(range(K),repeat=S)})
Y={}
for r in R:
    if r not in used: continue
    xs=[X[view(r,x)] for x in range(S)]
    for M in Ms: Y[(r,M)]=new()
    for t in itertools.product(range(K),repeat=S):
        cl.append([-xs[i][t[i]] for i in range(S)]+[Y[(r,tuple(sorted(t)))]])
    if '--amo' in opts:
        for a,b in itertools.combinations(Ms,2): cl.append([-Y[(r,a)],-Y[(r,b)]])
for v in sel:
    for a,b in itertools.combinations(G[v],2):
        for M in Ms: cl.append([-Y[(a,M)],-Y[(b,M)]])
if '--prec' in opts:
    # value precedence on symbols along view order: symbol c+1 used at view i only if c used before.
    # P[i][c] = symbol c used among views 0..i
    order=vs
    P=[[new() for c in range(K)] for _ in order]
    for i,v in enumerate(order):
        for c in range(K):
            # P[i][c] <-> P[i-1][c] or X[v][c]
            prev = P[i-1][c] if i>0 else None
            cl.append([-P[i][c], X[v][c]] + ([prev] if prev else []))
            cl.append([P[i][c], -X[v][c]])
            if prev: cl.append([P[i][c], -prev])
        for c in range(1,K):
            # X[v][c] -> P[i-1][c-1]
            cl.append([-X[v][c]] + ([P[i-1][c-1]] if i>0 else []))
with open(out,'w') as f:
    f.write(f"p cnf {nv} {len(cl)}\n")
    for c in cl: f.write(" ".join(map(str,c))+" 0\n")
json.dump({repr(v):X[v] for v in vs},open(out+'.map','w'))
print(nv,len(cl),file=sys.stderr)
