# Independent level-0 invariant of P(S): multiset over X of
# (X in Ann(Q), |Q-twin class of X|, sorted nonzero left fibre sizes, sorted nonzero right fibre sizes).
import sys, re
from collections import Counter
def expand(code,a,s,n=8):
    t=[[a]*n for _ in range(n)]
    for x in range(a):
        for y in range(a):
            v=code% s; code//=s
            t[x][y]= a if v==0 else a+v
    return t
def hexS(h):
    rows=h.split('.'); return [[int(c,16) for c in r] for r in rows]
def ptable(t):
    n=len(t); M=1<<n
    L=[[0]*n for _ in range(M)]
    for X in range(1,M):
        lb=X&-X; x=lb.bit_length()-1; Xp=X^lb
        for y in range(n):
            L[X][y]=L[Xp][y]|(1<<t[x][y])
    P=[[0]*M for _ in range(M)]
    for X in range(1,M):
        row=P[X]; LX=L[X]
        for Y in range(1,M):
            lb=Y&-Y; row[Y]=row[Y^lb]|LX[lb.bit_length()-1]
    return [r[1:] for r in P[1:]]
def inv0(t):
    P=ptable(t); m=len(P)
    cols=[tuple(P[j][i] for j in range(m)) for i in range(m)]
    rows=[tuple(r) for r in P]
    Zs=[i for i in range(m) if P[i][i]==i+1 and all(v==i+1 for v in rows[i]) and all(v==i+1 for v in cols[i])]
    assert len(Zs)==1
    Zm=Zs[0]+1
    keys=[(rows[i],cols[i]) for i in range(m)]
    tw=Counter(keys)
    out=[]
    for i in range(m):
        ann=all(v==Zm for v in rows[i]) and all(v==Zm for v in cols[i])
        lf=tuple(sorted(Counter(rows[i]).values()))
        rf=tuple(sorted(Counter(cols[i]).values()))
        out.append((ann,tw[keys[i]],lf,rf))
    return Counter(out)
def comm(t): return all(t[x][y]==t[y][x] for x in range(8) for y in range(8))
cases=[l.split() for l in open(sys.argv[1]) if l.strip()]
for c in cases:
    code,a,s=int(c[0]),int(c[1]),int(c[2]); S=expand(code,a,s); iS=inv0(S)
    for h in c[3:]:
        T=hexS(h); iT=inv0(T)
        print(code,a,s,h,"differ" if iS!=iT else "AGREE","S comm" if comm(S) else "S noncomm","SSig comm" if comm(T) else "SSig noncomm",flush=True)
