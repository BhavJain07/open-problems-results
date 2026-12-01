# pairs file -> CNF over one-hot X (var v*K+c+1). usage: pairs2cnf.py pairs K out [--prec]
import sys, itertools
inp,K,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; prec='--prec' in sys.argv
L=open(inp).read().split('\n'); NV,NP=map(int,L[0].split())
x=lambda v,c: v*K+c+1
cl=[]
for v in range(NV):
    cl.append([x(v,c) for c in range(K)])
    for a,b in itertools.combinations(range(K),2): cl.append([-x(v,a),-x(v,b)])
for l in L[1:1+NP]:
    t=list(map(int,l.split())); n=t[0]; da=t[1:1+n]; db=t[1+n:1+2*n]
    for ta in itertools.product(range(K),repeat=n):
        for tb in itertools.product(range(K),repeat=n):
            if sorted(ta)==sorted(tb):
                cl.append([-x(da[i],ta[i]) for i in range(n)]+[-x(db[i],tb[i]) for i in range(n)])
nv=NV*K
if prec:  # value precedence over view order 0..NV-1 (symbol-permutation symmetry)
    P={}
    for i in range(NV):
        for c in range(K):
            nv+=1; P[i,c]=nv
            cl.append([-P[i,c],x(i,c)]+([P[i-1,c]] if i else [])); cl.append([P[i,c],-x(i,c)])
            if i: cl.append([P[i,c],-P[i-1,c]])
        for c in range(1,K): cl.append([-x(i,c)]+([P[i-1,c-1]] if i else []))
with open(out,'w') as f:
    f.write(f"p cnf {nv} {len(cl)}\n")
    for c in cl: f.write(" ".join(map(str,c))+" 0\n")
print(nv,len(cl))
