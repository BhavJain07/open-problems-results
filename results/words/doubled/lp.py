# tiny exact LP feasibility (Fractions): is there x>=0 with A x <= b, sum x = 1 ?  (Phase-1 simplex, Bland's rule)
from fractions import Fraction as Fr
def feasible(A,b,n):
    # constraints: A x + s = b (s>=0), sum x = 1. Use artificial variables for rows with negative b and for sum row.
    rows=[]; rhs=[]
    m=len(A)
    for i in range(m):
        r=[Fr(v) for v in A[i]]; bi=Fr(b[i])
        rows.append((r,bi))
    # variables: x (n), slack (m), artificial (m+1)
    N=n+m+m+1
    T=[]; basis=[]
    for i,(r,bi) in enumerate(rows):
        row=[Fr(0)]*N
        sgn=1 if bi>=0 else -1
        for j in range(n): row[j]=sgn*r[j]
        row[n+i]=Fr(sgn)
        row[n+m+i]=Fr(1)
        T.append(row+[sgn*bi]); basis.append(n+m+i)
    row=[Fr(0)]*N
    for j in range(n): row[j]=Fr(1)
    row[n+m+m]=Fr(1); T.append(row+[Fr(1)]); basis.append(n+m+m)
    R=len(T)
    # objective: minimize sum of artificials -> maximize -sum
    def obj():
        c=[Fr(0)]*(N+1)
        for i in range(R):
            if basis[i]>=n+m:
                for j in range(N+1): c[j]+=T[i][j]
        return c
    while True:
        c=obj()
        piv=None
        for j in range(n+m):  # never re-enter artificials
            if c[j]>0 and j not in basis: piv=j; break
        if piv is None: break
        best=None
        for i in range(R):
            if T[i][piv]>0:
                ratio=T[i][N]/T[i][piv]
                if best is None or ratio<best[0] or (ratio==best[0] and basis[i]<basis[best[1]]): best=(ratio,i)
        if best is None: break
        i=best[1]; pv=T[i][piv]; T[i]=[v/pv for v in T[i]]
        for k in range(R):
            if k!=i and T[k][piv]!=0:
                f=T[k][piv]; T[k]=[a-f*bb for a,bb in zip(T[k],T[i])]
        basis[i]=piv
    art=sum(T[i][N] for i in range(R) if basis[i]>=n+m)
    return art==0
