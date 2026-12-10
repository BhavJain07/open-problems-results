#!/usr/bin/env python3
"""Lattice (good-lattice-point) constructions for k=3 LHDs, used only as witness seeds.
Families: x_i = (i*g + c) mod m for m=n (rows 0..n-1) and m=n+1 (rows 1..n, value 0 never hit
when c=0... we keep only genuine permutations).  Also Williams transform w(x)=2x if x<m/2 else 2(m-x)-1."""
import sys, itertools, math
def md(P):
    return min(sum((a-b)**2 for a,b in zip(p,q)) for p,q in itertools.combinations(P,2))
def perms(n):
    out = {}
    for m in (n, n+1, n+2):
        for g in range(1, m):
            for c in range(m):
                rows = list(range(n)) if m == n else list(range(1, n+1))
                col = [(i*g + c) % m for i in rows]
                for w in (0, 1):
                    v = col if not w else [2*x if 2*x < m else 2*(m-x)-1 for x in col]
                    s = sorted(set(v))
                    if len(s) != n: continue
                    rk = {x: r for r, x in enumerate(s)}
                    out[tuple(rk[x] for x in v)] = 1
    return list(out)
n = int(sys.argv[1]); best = (0, None)
P = perms(n)
for p1 in P:
    for p2 in P:
        D = md([(i, p1[i], p2[i]) for i in range(n)])
        if D > best[0]: best = (D, (p1, p2))
D, (p1, p2) = best
print(f"# n={n} best lattice min_dist={D}")
for i in range(n): print(i, p1[i], p2[i])
