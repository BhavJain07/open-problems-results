#!/usr/bin/env python3
"""Exhaustive search for C4-free 7-regular graphs on 46 vertices admitting a semiregular
automorphism of order 23 (bicirculants over Z_23), and C4-free 7-regular circulants on Z_46.
Vertices (i,0),(i,1), i in Z_23; (i,0)~(i+s,0) s in S0; (i,1)~(i+s,1) s in S1; (i,0)~(i+t,1) t in T.
Degree 7: |S0|+|T| = |S1|+|T| = 7 with S0,S1 symmetric subsets of Z_23\\{0} (so |T| odd).
C4-free <=> every pair of vertices has <= 1 common neighbour:
  r_S0(d)+r_T(d) <= 1, r_S1(d)+r_T(d) <= 1 (d != 0), and
  #{s in S0: d-s in T} + #{t in T: t-d in S1} <= 1 for all d,
where r_X(d) = #{x in X : x-d in X}.  Every hit is re-checked on the explicit graph."""
import itertools, sys
p = 23
def r(X):
    R = [0] * p
    for a in X:
        for b in X:
            if a != b: R[(a - b) % p] += 1
    return R
half = list(range(1, 12))
def symsets(k):
    for c in itertools.combinations(half, k // 2):
        yield frozenset(list(c) + [p - x for x in c])
def explicit_check(S0, S1, T):
    n = 46; adj = [set() for _ in range(n)]
    def add(a, b): adj[a].add(b); adj[b].add(a)
    for i in range(p):
        for s in S0: add(i, (i + s) % p)
        for s in S1: add(p + i, p + (i + s) % p)
        for t in T: add(i, p + (i + t) % p)
    if any(len(a) != 7 for a in adj): return False
    return all(len(adj[a] & adj[b]) <= 1 for a, b in itertools.combinations(range(n), 2))
found = 0; checked = 0
for tsize in (1, 3, 5, 7):
    ssize = 7 - tsize
    if ssize % 2: continue
    Ss = list(symsets(ssize))
    rS = {S: r(S) for S in Ss}
    for Trest in itertools.combinations(range(1, p), tsize - 1):
        T = (0,) + Trest
        rT = r(T)
        if any(v > 1 for v in rT[1:]): continue
        ok0 = [S for S in Ss if all(rS[S][d] + rT[d] <= 1 for d in range(1, p))]
        if not ok0: continue
        Tset = set(T)
        for S0 in ok0:
            c0 = [sum(1 for s in S0 if (d - s) % p in Tset) for d in range(p)]
            if any(v > 1 for v in c0): continue
            for S1 in ok0:
                checked += 1
                if all(c0[d] + sum(1 for t in T if (t - d) % p in S1) <= 1 for d in range(p)):
                    if explicit_check(S0, S1, T):
                        found += 1
                        print('FOUND', sorted(S0), sorted(S1), T, flush=True)
print('bicirculants: candidate (S0,S1,T) triples passing pair tests:', checked, 'found:', found)
# circulants on Z_46: symmetric 7-sets containing 23
q = 46; cfound = 0
for c in itertools.combinations(range(1, 23), 3):
    S = set(c) | {q - x for x in c} | {23}
    R = [0] * q
    for a in S:
        for b in S:
            if a != b: R[(a - b) % q] += 1
    if all(v <= 1 for v in R[1:]):
        cfound += 1; print('CIRCULANT', sorted(S))
print('circulants found:', cfound)
