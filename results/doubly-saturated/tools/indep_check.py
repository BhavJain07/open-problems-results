#!/usr/bin/env python3
"""indep_check.py t edges_file [witness_out]
Independent (pure Python, int-bitmask) checker of the four doubly-saturated R(3,t) properties.
It shares no code with dscheck.c. The algorithms differ too:
  * alpha: branch on a minimum-degree vertex v (some maximum independent set meets N[v]),
    pruned by the bound |P| - (greedy matching size).
  * criticality: for each edge uv, search for an independent (t-2)-set among the common
    non-neighbours; the explicit witness t-set is re-verified edge by edge, and written out
    if witness_out is given.
"""
import sys
from functools import lru_cache

t = int(sys.argv[1])
with open(sys.argv[2]) as f:
    n, m = map(int, f.readline().split())
    E = [tuple(map(int, f.readline().split())) for _ in range(m)]
N = [0] * n
for u, v in E:
    assert u != v
    N[u] |= 1 << v; N[v] |= 1 << u
assert len({(min(u, v), max(u, v)) for u, v in E}) == m, "duplicate edges"
def bits(x):
    while x:
        b = x & -x; yield b.bit_length() - 1; x ^= b
pc = lambda x: bin(x).count('1')

ok = True
# 1. triangle-free
tri = [(u, v) for u, v in E if N[u] & N[v]]
print("triangle-free:", not tri); ok &= not tri
# 2. maximal triangle-free
full = (1 << n) - 1
bad = [(u, v) for u in range(n) for v in range(u + 1, n) if not (N[u] >> v) & 1 and not (N[u] & N[v])]
print("every non-edge has a common neighbour:", not bad); ok &= not bad

def matching_bound(P):
    cnt, Q = 0, P
    while Q:
        v = (Q & -Q).bit_length() - 1; Q &= ~(1 << v)
        nb = N[v] & Q
        if nb:
            w = (nb & -nb).bit_length() - 1; Q &= ~(1 << w); cnt += 1
    return pc(P) - cnt

def alpha_at_least(P, k):
    """return an independent set (list) of size >= k inside P, or None"""
    if k <= 0: return []
    if pc(P) < k or matching_bound(P) < k: return None
    # min degree vertex
    best, bv = None, None
    for v in bits(P):
        d = pc(N[v] & P)
        if best is None or d < best:
            best, bv = d, v
            if d <= 1: break
    for u in bits((N[bv] & P) | (1 << bv)):
        r = alpha_at_least(P & ~N[u] & ~(1 << u), k - 1)
        if r is not None: return [u] + r
    return None

I = alpha_at_least(full, t - 1)
J = alpha_at_least(full, t)
assert I is not None and all(not (N[a] >> b) & 1 for a in I for b in I)
print(f"alpha >= {t-1}: True (witness {sorted(I)});  alpha >= {t}: {J is not None}")
ok &= (J is None)
# 4. criticality
wits = []
crit_ok = True
for u, v in E:
    C = full & ~N[u] & ~N[v] & ~(1 << u) & ~(1 << v)
    W = alpha_at_least(C, t - 2)
    if W is None:
        crit_ok = False; print("non-critical edge", u, v); break
    S = [u, v] + W
    assert len(set(S)) == t
    pairs = [(a, b) for i, a in enumerate(S) for b in S[i + 1:] if (N[a] >> b) & 1]
    assert pairs == [(u, v)], pairs
    wits.append(S)
print("deleting any edge creates an independent t-set:", crit_ok); ok &= crit_ok
if len(sys.argv) > 3 and crit_ok:
    with open(sys.argv[3], 'w') as f:
        for S in wits: f.write(' '.join(map(str, S)) + '\n')
print("RESULT:", "DOUBLY SATURATED" if ok else "NOT doubly saturated", f"R(3,{t})-good, n={n}")
sys.exit(0 if ok else 1)
