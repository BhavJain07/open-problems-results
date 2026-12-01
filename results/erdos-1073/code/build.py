# Read incidences "n q v" and enumerate all composite u <= X dividing some n!+1.
import sys
from collections import defaultdict
X=int(sys.argv[1]); inc=defaultdict(list)
for line in open(sys.argv[2]):
    n,q,v=map(int,line.split()); inc[n].append((q,v))
U={}
for n,lst in inc.items():
    lst.sort()
    def rec(i,u,om):
        if om>=2 and u not in U: U[u]=n
        for j in range(i,len(lst)):
            q,v=lst[j]
            if u*q>X: break
            w=u
            for e in range(1,v+1):
                w*=q
                if w>X: break
                rec(j+1,w,om+e)
    rec(0,1,0)
for u in sorted(U): print(u,U[u])
