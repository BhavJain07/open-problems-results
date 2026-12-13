"""Own encoder (written for this re-check, independent of the project's code).
usage: mkcnf.py r listA i listB j K out.cnf   -> CNF 'G_i box H_j has an r-dominating set of size <= K'
       mkcnf.py check r list idx              -> brute-force gamma_r and rho_2r of a listed graph"""
import sys, itertools
from collections import deque
def load(fn):
    gs=[]
    for l in open(fn):
        t=l.split()
        if not t: continue
        n,g,rho=int(t[0]),int(t[1]),int(t[2]); rows=[int(x,16) for x in t[3:3+n]]
        adj=[[j for j in range(n) if rows[i]>>j&1] for i in range(n)]
        assert all(i in adj[j] for i in range(n) for j in adj[i]), "asymmetric"
        gs.append((n,g,rho,adj))
    return gs
def apsp(n,adj):
    D=[]
    for s in range(n):
        d=[None]*n; d[s]=0; q=deque([s])
        while q:
            x=q.popleft()
            for y in adj[x]:
                if d[y] is None: d[y]=d[x]+1; q.append(y)
        assert None not in d, "disconnected"
        D.append(d)
    return D
def gamma(n,D,r):
    for k in range(1,n+1):
        for S in itertools.combinations(range(n),k):
            if all(any(D[s][v]<=r for s in S) for v in range(n)): return k
def rho(n,D,r2):
    best=1
    for k in range(2,n+1):
        ok=False
        for S in itertools.combinations(range(n),k):
            if all(D[a][b]>r2 for a,b in itertools.combinations(S,2)): ok=True;break
        if not ok: break
        best=k
    return best
if sys.argv[1]=='check':
    r=int(sys.argv[2]); gs=load(sys.argv[3])
    for idx in map(int,sys.argv[4].split(',')):
        n,g,rh,adj=gs[idx]; D=apsp(n,adj)
        print(idx,n,"file:",g,rh,"recomputed:",gamma(n,D,r),rho(n,D,2*r))
    sys.exit()
r=int(sys.argv[1]); G=load(sys.argv[2])[int(sys.argv[3])]; H=load(sys.argv[4])[int(sys.argv[5])]; K=int(sys.argv[6])
m,DG=G[0],apsp(G[0],G[3]); n,DH=H[0],apsp(H[0],H[3])
V=m*n; var=lambda a,b:a*n+b+1
cl=[]
for a in range(m):
    for b in range(n):
        cl.append([var(x,y) for x in range(m) for y in range(n) if DG[x][a]+DH[y][b]<=r])
# Sinz sequential counter: sum x_1..x_V <= K ; s(i,j) = "at least j of x_1..x_i true", j=1..K
top=V; s={}
for i in range(1,V+1):
    for j in range(1,K+1):
        top+=1; s[i,j]=top
for i in range(1,V+1):
    cl.append([-i,s[i,1]])
    if i>1:
        for j in range(1,K+1): cl.append([-s[i-1,j],s[i,j]])
        for j in range(2,K+1): cl.append([-i,-s[i-1,j-1],s[i,j]])
        cl.append([-i,-s[i-1,K]])
with open(sys.argv[7],'w') as f:
    f.write(f"p cnf {top} {len(cl)}\n")
    for c in cl: f.write(' '.join(map(str,c))+' 0\n')
print("m",m,"n",n,"V",V,"K",K,"vars",top,"clauses",len(cl))
