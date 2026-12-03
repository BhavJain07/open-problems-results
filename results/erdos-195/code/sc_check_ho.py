import sys
from ho_nat import extend
def v2(n): n=abs(n); return (n&-n).bit_length()-1
P=[]
for n in range(int(sys.argv[1])):
    if n not in P: P=extend(P,{n})
pos={x:i for i,x in enumerate(P)}
S=set(P)
# SC (N-version) with designation centre iff bit_k==0, check only pairs fully inside prefix
viol=0; ex=[]
for x in P:
    for y in P:
        if pos[y]>=pos[x] : continue
        r=x-y; k=v2(r)
        if (x>>k)&1: continue  # x non-centre at level k
        z=2*x-y
        if z<0: continue
        if z not in S or pos[z]>pos[x]:
            viol+=1
            if len(ex)<10: ex.append((y,x,z, z in S))
print(len(P),'violations',viol,ex)
