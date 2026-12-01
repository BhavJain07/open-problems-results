# emit pairs file: each line "na v1..vna | v1..vnb" using view indices in all_views order
import sys, itertools
from collections import Counter
from common import *
S=int(sys.argv[1])
vs=all_views(S); vi={v:i for i,v in enumerate(vs)}; G=groups(S)
pairs=set()
for v,rs in G.items():
    for a,b in itertools.combinations(rs,2):
        A=Counter(vi[view(a,x)] for x in range(S)); B=Counter(vi[view(b,x)] for x in range(S))
        da=tuple(sorted((A-B).elements())); db=tuple(sorted((B-A).elements()))
        pairs.add(tuple(sorted([da,db])))
print(len(vs),len(pairs))
for da,db in sorted(pairs):
    print(len(da)," ".join(map(str,da))," ".join(map(str,db)))
