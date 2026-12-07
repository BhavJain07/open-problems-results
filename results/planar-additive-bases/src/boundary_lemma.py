#!/usr/bin/env python3
"""Checks for the Boundary Lemma (RESULT.md, Theorem 1) and its corollaries.
Triangular lattice in (1,w) coordinates: hexagon P(p,q,r1,r2) = {0<=u<=p, 0<=v<=q, -r1<=u-v<=r2},
lattice neighbours +-(1,0), +-(0,1), +-(1,1)."""
N = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)]
def P(p, q, r1, r2): return {(u, v) for u in range(p+1) for v in range(q+1) if -r1 <= u-v <= r2}
def bd(S): return {x for x in S if any((x[0]+a, x[1]+b) not in S for a, b in N)}
def ss(A): return {(a[0]+b[0], a[1]+b[1]) for a in A for b in A}
# (1) the lemma for all hexagons with p,q <= 8
tot = 0
for p in range(1, 9):
    for q in range(1, 9):
        for r1 in range(q+1):
            for r2 in range(p+1):
                S = P(p, q, r1, r2)
                assert ss(S) <= ss(bd(S)); tot += 1
print("lemma checked on", tot, "hexagons")
# (2) anchored family: |bd P_n| = 3n + (n mod 2), covers T_n, n <= 40
for n in range(1, 41):
    B = bd(P(n, n, (n+1)//2, (n+1)//2))
    T = {(u, v) for u in range(2*n+1) for v in range(2*n+1) if abs(u-v) <= n}
    assert len(B) == 3*n + n % 2 and T <= ss(B)
print("anchored construction ok for n<=40")
# (3) centred: boundary of H_m (6m points) covers H_2m, m <= 30
hn = lambda p: max(abs(p[0]), abs(p[1]), abs(p[0]+p[1]))
for m in range(1, 31):
    B = [(x, y) for x in range(-m, m+1) for y in range(-m, m+1) if hn((x, y)) == m]
    S = ss(B)
    assert len(B) == 6*m and all((x, y) in S for x in range(-2*m, 2*m+1) for y in range(-2*m, 2*m+1) if hn((x, y)) <= 2*m)
print("centred boundary basis ok for m<=30")
