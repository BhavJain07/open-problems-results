"""Direct CNF for 5R{K}E: only X[v][c] vars. For each group pair (a,b), cancel shared views
and forbid every assignment where the remaining multisets coincide.
usage: gendirect.py S K out.cnf [--prec]"""
import sys, itertools, json
from collections import Counter
from common import *
S=int(sys.argv[1]); K=int(sys.argv[2]); out=sys.argv[3]; opts=sys.argv[4:]
vs=all_views(S); G=groups(S)
X={v:[i*K+c+1 for c in range(K)] for i,v in enumerate(vs)}
vi={v:i for i,v in enumerate(vs)}
Xi={i:X[v] for i,v in enumerate(vs)}
nv=len(vs)*K
cl=[]
for v in vs:
    cl.append(X[v][:])
    for a,b in itertools.combinations(X[v],2): cl.append([-a,-b])
pairs=set()
for v,rs in G.items():
    for a,b in itertools.combinations(rs,2):
        A=Counter(vi[view(a,x)] for x in range(S)); B=Counter(vi[view(b,x)] for x in range(S))
        da=tuple(sorted((A-B).elements())); db=tuple(sorted((B-A).elements()))
        key=tuple(sorted([da,db]))
        pairs.add(key)
hist=Counter(len(p[0]) for p in pairs); print('pairs',len(pairs),'diff sizes',dict(hist),file=sys.stderr)
for da,db in sorted(pairs):
    assert len(da)==len(db) and not set(da)&set(db)
    allv=da+db
    # a view may repeat? within a row views are distinct; da, db disjoint
    for ta in itertools.product(range(K),repeat=len(da)):
        for tb in itertools.product(range(K),repeat=len(db)):
            if sorted(ta)==sorted(tb):
                cl.append([-Xi[da[i]][ta[i]] for i in range(len(da))]+[-Xi[db[i]][tb[i]] for i in range(len(db))])
if '--prec' in opts:
    P=[[None]*K for _ in vs]
    for i,v in enumerate(vs):
        for c in range(K):
            nv+=1; P[i][c]=nv
            prev=P[i-1][c] if i>0 else None
            cl.append([-P[i][c],X[v][c]]+([prev] if prev else [])); cl.append([P[i][c],-X[v][c]])
            if prev: cl.append([P[i][c],-prev])
        for c in range(1,K): cl.append([-X[v][c]]+([P[i-1][c-1]] if i>0 else []))
with open(out,'w') as f:
    f.write(f"p cnf {nv} {len(cl)}\n")
    for c in cl: f.write(" ".join(map(str,c))+" 0\n")
json.dump({repr(v):X[v] for v in vs},open(out+'.map','w'))
print(nv,len(cl),file=sys.stderr)
