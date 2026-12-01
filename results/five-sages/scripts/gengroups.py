# groups file: per group (view index) list of pairs (as in pairs5.txt line numbers)
import sys, itertools
from collections import Counter
from common import *
S=5; vs=all_views(S); vi={v:i for i,v in enumerate(vs)}; G=groups(S)
P=[l for l in open('../work/pairs5.txt').read().split('\n')[1:] if l]
idx={}
for i,l in enumerate(P):
    t=list(map(int,l.split())); n=t[0]; idx[(tuple(t[1:1+n]),tuple(t[1+n:]))]=i
out=[]
for v in vs:
    ps=[]
    for a,b in itertools.combinations(G[v],2):
        A=Counter(vi[view(a,x)] for x in range(S)); B=Counter(vi[view(b,x)] for x in range(S))
        da=tuple(sorted((A-B).elements())); db=tuple(sorted((B-A).elements()))
        k=tuple(sorted([da,db])); ps.append(idx[k])
    out.append(ps)
print(len(out))
for ps in out: print(len(ps)," ".join(map(str,ps)))
