# Independent audit: verify group tables are groups and identify iso type by invariants.
import sys, os, math
from collections import Counter
def load(p):
    t=open(p).read().split(); n=int(t[0]); v=list(map(int,t[1:]))
    assert len(v)==n*n, p
    return n,[v[i*n:(i+1)*n] for i in range(n)]
def check(n,M):
    e=[i for i in range(n) if all(M[i][j]==j and M[j][i]==j for j in range(n))]
    assert len(e)==1; e=e[0]
    for r in M: assert sorted(r)==list(range(n))
    for c in range(n): assert sorted(M[r][c] for r in range(n))==list(range(n))
    for a in range(n):
        for b in range(n):
            ab=M[a][b]
            for c in range(n):
                assert M[ab][c]==M[a][M[b][c]]
    def order(x):
        k,y=1,x
        while y!=e: y=M[y][x]; k+=1
        return k
    ords=Counter(order(x) for x in range(n))
    abel=all(M[a][b]==M[b][a] for a in range(n) for b in range(n))
    center=sum(all(M[a][b]==M[b][a] for b in range(n)) for a in range(n))
    expo=1
    for o in ords: expo=expo*o//math.gcd(expo,o)
    return e,abel,center,expo,dict(sorted(ords.items()))
d=sys.argv[1]
for f in sorted(os.listdir(d)):
    n,M=load(os.path.join(d,f))
    e,abel,center,expo,ords=check(n,M)
    print(f"{f:20s} n={n} e={e} abelian={abel} |Z|={center} exp={expo} cyclic={expo==n} orders={ords}")
