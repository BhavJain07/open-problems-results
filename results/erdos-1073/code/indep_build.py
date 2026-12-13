# Independent builder: from pairs "n q" (q | n!+1, q prime), compute v_q(n!+1) directly
# (capped by X) and enumerate composite u <= X dividing n!+1 with all prime factors from the list.
import sys
from collections import defaultdict
X=int(sys.argv[1]); pairs=defaultdict(list)
for line in open(sys.argv[2]):
    n,q,e=map(int,line.split()); pairs[n].append((q,e))
def factmod(n,m):
    r=1%m
    for k in range(2,n+1): r=r*k%m
    return r
out=set()
for n,qs in pairs.items():
    fac=sorted(qs)
    # all products of prime powers <= X
    prods=[(1,0)]
    for q,e in fac:
        new=[]
        for u,om in prods:
            w=u
            for k in range(1,e+1):
                w*=q
                if w>X: break
                new.append((w,om+k))
        prods+=new
    for u,om in prods:
        if om>=2: out.add(u)
for u in sorted(out): print(u)
