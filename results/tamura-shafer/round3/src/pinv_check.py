# For each residual candidate (S, S_Sigma): compare exact isomorphism invariants of P(S) and P(S_Sigma).
# Invariant: multiset over X of (sorted left fibre sizes, sorted right fibre sizes, #factorisations, #square roots),
# then one round of colour refinement on the Cayley table.
import sys
from collections import Counter
def ptab(rows):
    n = len(rows); T = [[int(c) for c in r] for r in rows]; Q = (1 << n) - 1
    lx = [[0]*(Q+1) for _ in range(n)]
    for x in range(n):
        for m in range(1, Q+1):
            y = (m & -m).bit_length() - 1; lx[x][m] = lx[x][m & (m-1)] | (1 << T[x][y])
    P = [[0]*(Q+1) for _ in range(Q+1)]
    for X in range(1, Q+1):
        xs = [x for x in range(n) if X >> x & 1]
        for Y in range(1, Q+1):
            r = 0
            for x in xs: r |= lx[x][Y]
            P[X][Y] = r
    return P, Q
def inv(P, Q):
    fac = Counter(); sq = Counter()
    for X in range(1, Q+1):
        for Y in range(1, Q+1):
            fac[P[X][Y]] += 1
        sq[P[X][X]] += 1
    col = {}
    for X in range(1, Q+1):
        l = tuple(sorted(Counter(P[X][Y] for Y in range(1, Q+1)).values()))
        r = tuple(sorted(Counter(P[Y][X] for Y in range(1, Q+1)).values()))
        col[X] = hash((l, r, fac[X], sq[X]))
    for _ in range(2):   # refinement rounds
        new = {}
        for X in range(1, Q+1):
            new[X] = hash((col[X], tuple(sorted(Counter((col[Y], col[P[X][Y]]) for Y in range(1, Q+1)).items())),
                           tuple(sorted(Counter((col[Y], col[P[Y][X]]) for Y in range(1, Q+1)).items()))))
        col = new
    return sorted(Counter(col.values()).values()), Counter(col.values())
for line in open(sys.argv[1]):
    s = line.split('S=')[1].split()[0].split(','); f = line.split('SF=')[1].split()[0].split(',')
    a, b = inv(*ptab(s)), inv(*ptab(f))
    print('S=', ','.join(s), ' P-invariants', 'DIFFER (fake frame)' if a[1] != b[1] else 'AGREE (needs exact test)')
