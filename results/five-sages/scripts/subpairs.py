# pairs from groups selected by predicate on view (x,L,R). usage: subpairs.py S expr out
import sys, itertools
from collections import Counter
from common import *
S=int(sys.argv[1]); pred=eval("lambda x,L,R: "+sys.argv[2]); out=sys.argv[3]
vs=all_views(S); vi={v:i for i,v in enumerate(vs)}; G=groups(S)
pairs=set()
for v,rs in G.items():
    if not pred(*v): continue
    for a,b in itertools.combinations(rs,2):
        A=Counter(vi[view(a,x)] for x in range(S)); B=Counter(vi[view(b,x)] for x in range(S))
        da=tuple(sorted((A-B).elements())); db=tuple(sorted((B-A).elements()))
        pairs.add(tuple(sorted([da,db])))
with open(out,'w') as f:
    f.write(f"{len(vs)} {len(pairs)}\n")
    for da,db in sorted(pairs): f.write(f"{len(da)} {' '.join(map(str,da))} {' '.join(map(str,db))}\n")
print(len(pairs))
