import sys
from collections import Counter,defaultdict
X=int(sys.argv[1])
inc=defaultdict(dict)
for l in open(sys.argv[2]):
    n,q,v=map(int,l.split()); inc[n][q]=v
def fac(u):
    f={};d=2
    while d*d<=u:
        while u%d==0: f[d]=f.get(d,0)+1; u//=d
        d+=1 if d==2 else 2
    if u>1: f[u]=f.get(u,0)+1
    return f
C=Counter(); W=0; tot=0; mult=Counter()
for l in open(sys.argv[3]):
    u=int(l.split()[0]); f=fac(u); p=min(f); Om=sum(f.values())
    ns=[n for n in range(p) if all(inc[n].get(q,0)>=e for q,e in f.items())]
    tot+=1; C[(Om,len(f))]+=1; mult[len(ns)]+=1
    if p-1 in ns: W+=1
print('total',tot,'(Omega,omega):',dict(C)); print('u with n=P^-(u)-1 a witness:',W); print('#witness n per u:',dict(mult))
