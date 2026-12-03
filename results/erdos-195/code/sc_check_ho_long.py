# Verify that Ho's N-listing satisfies SC_0 (N-relaxed) on long prefixes, counting checked pairs.
import sys
from ho_nat import extend
def v2(n): n=abs(n); return (n&-n).bit_length()-1
P=[]
N=int(sys.argv[1])
for n in range(N):
    if n not in P: P=extend(P,{n})
pos={x:i for i,x in enumerate(P)}
checked=0; viol=0
for i,x in enumerate(P):
    for j in range(i):
        y=P[j]; k=v2(x-y)
        if (x>>k)&1: continue
        z=2*x-y
        if z<0: continue
        checked+=1
        if not (z in pos and pos[z]<i): viol+=1
print('stages',N,'prefix length',len(P),'max bits',max(P).bit_length(),'constrained pairs',checked,'violations',viol)
