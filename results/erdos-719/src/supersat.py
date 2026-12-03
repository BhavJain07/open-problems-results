#!/usr/bin/env python3
"""Lower bounds s_n(m) <= min #K_4^3 over 3-graphs on n vertices with m edges, by vertex averaging:
   k4(G) = (1/(n-4)) * sum_v k4(G - v),  e(G - v) = m - d_v,  sum_v (m - d_v) = (n-3) m,
   so s_n(m) >= ceil( min { sum_v s_{n-1}(e_v) : sum e_v = (n-3)m, max(0, m - C(n-1,2)) <= e_v <= min(m, C(n-1,3)) } / (n-4) ).
Base: exact values for n = 5 (computed by brute force here), or an override file of exact values.
Usage: supersat.py N [exactfile]   (exactfile lines: n m s)"""
import sys
from itertools import combinations
from math import comb

def brute(n):
    T = list(combinations(range(n), 3)); idx = {t: i for i, t in enumerate(T)}
    Q = [[idx[c] for c in combinations(q, 3)] for q in combinations(range(n), 4)]
    best = [10**9] * (len(T) + 1)
    for mask in range(1 << len(T)):
        m = bin(mask).count('1')
        k = sum(1 for q in Q if all(mask >> e & 1 for e in q))
        if k < best[m]: best[m] = k
    return best

N = int(sys.argv[1])
s = {5: brute(5)}
exact = {}
if len(sys.argv) > 2:
    for line in open(sys.argv[2]):
        a = line.split()
        if len(a) == 3: exact[(int(a[0]), int(a[1]))] = int(a[2])
for n in range(6, N + 1):
    prev = s[n - 1]; M = comb(n, 3); cur = []
    for m in range(M + 1):
        lo = max(0, m - comb(n - 1, 2)); hi = min(m, comb(n - 1, 3)); total = (n - 3) * m
        # DP over n vertices: minimal sum of prev[e_v] with sum e_v = total
        INF = 10**9
        dp = {0: 0}
        for v in range(n):
            nd = {}
            for acc, val in dp.items():
                for e in range(lo, hi + 1):
                    a2 = acc + e
                    if a2 > total: break
                    # remaining vertices must be able to reach total
                    rem = n - v - 1
                    if a2 + rem * hi < total: continue
                    w = val + prev[e]
                    if w < nd.get(a2, INF): nd[a2] = w
            dp = nd
        b = dp.get(total, INF)
        val = -(-b // (n - 4))
        if (n, m) in exact: val = max(val, exact[(n, m)])
        cur.append(val)
    s[n] = cur
for n in sorted(s):
    print(n, ' '.join('%d:%d' % (m, v) for m, v in enumerate(s[n]) if v > 0))
