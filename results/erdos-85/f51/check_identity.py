#!/usr/bin/env python3
"""Checks the local identity (*)  a_v + sigma_v = n-1-7d+2t_v  (a_v = sum_{u in N(v)} (deg u - 7),
sigma_v = #vertices at distance >= 3) on C4-free graphs given as edge lists, and counts
m-vector orbits for the anchored cases of PLAN.md."""
import sys, itertools
def load(fn):
    L = open(fn).read().split()
    if L[0] == 'n': n = int(L[1]); E = L[2:]
    else: n = int(L[0]); E = L[2:]
    adj = [set() for _ in range(n)]
    for i in range(len(E) // 2):
        a, b = int(E[2 * i]), int(E[2 * i + 1]); adj[a].add(b); adj[b].add(a)
    return n, adj
def check(fn):
    n, adj = load(fn)
    assert all(len(adj[i] & adj[j]) <= 1 for i, j in itertools.combinations(range(n), 2)), 'not C4-free'
    bad = 0
    for v in range(n):
        d = len(adj[v]); t = sum(1 for i, j in itertools.combinations(adj[v], 2) if j in adj[i])
        d2 = set().union(*(adj[u] for u in adj[v])) - adj[v] - {v}
        sigma = n - 1 - d - len(d2); a = sum(len(adj[u]) - 7 for u in adj[v])
        if a + sigma != n - 1 - 7 * d + 2 * t: bad += 1
    print(fn, 'n', n, 'identity violations', bad)
for fn in sys.argv[1:]: check(fn)
# m-vector orbit counts: blocks grouped into matched pairs (interchangeable pairs, swappable inside)
# and unmatched blocks (fully interchangeable).  Count = multisets.
from math import comb
def orbits(pairs, unm, mmax_unm):
    P = comb(6 + pairs - 1, pairs)            # multisets of `pairs` unordered pairs from {0,1,2}
    vals = mmax_unm + 1
    Q = comb(vals + unm - 1, unm)
    return P * Q
for name, p, u, mm in (('n49 t4', 4, 0, 3), ('n51 T3 (t3)', 3, 2, 3), ('n51 T4 (t4,|D|=2)', 4, 0, 3),
                       ('n53 t2', 2, 4, 3), ('n53 t3 (|D|=2)', 3, 2, 3), ('n53 t4 (|D|=4)', 4, 0, 3)):
    print(name, 'm-vector orbits', orbits(p, u, mm))
