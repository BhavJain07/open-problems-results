#!/usr/bin/env python3
"""Soundness test of the geng PRUNE hook prune_a1.c on n=11 (same binary, analogous predicate
chi(H) > n-7).  Inputs: (1) T's from plain geng whose complement is not 4-colourable,
(2) output of the pruned geng with the same options.  Checks Q <= A <= Q'' where
  Q   = those T with: every 7-set spans >= 2 edges, and every s-set (s >= 9) spans
        >= C(s,2) - 4s + 5 edges          (all predicates, on all subsets),
  Q'' = those T with: every 7-set spans >= 2 edges, and e(T) >= C(n,2) - 4n + 5,
  A   = pruned geng output.  (Q <= A shows the hook never rejects a valid graph.)"""
import sys, itertools, json
import networkx as nx
from math import comb
plain = [l.strip() for l in open(sys.argv[1]) if l.strip()]
A = set(l.strip() for l in open(sys.argv[2]) if l.strip())
Q, Q2 = set(), set()
def bits(g6):
    T = nx.from_graph6_bytes(g6.encode()); n = T.number_of_nodes()
    adj = [0] * n
    for u, w in T.edges(): adj[u] |= 1 << w; adj[w] |= 1 << u
    return n, adj, T.number_of_edges()
def e_in(adj, S):
    m = 0
    for v in S: m |= 1 << v
    return sum(bin(adj[v] & m).count('1') for v in S) // 2
for g6 in plain:
    n, adj, e = bits(g6)
    if any(e_in(adj, S) <= 1 for S in itertools.combinations(range(n), 7)): continue
    if e >= comb(n, 2) - 4 * n + 5: Q2.add(g6)
    if all(e_in(adj, S) >= comb(s, 2) - 4 * s + 5 for s in range(9, n + 1) for S in itertools.combinations(range(n), s)):
        Q.add(g6)
r = {'plain_chi_ok': len(plain), 'Q': len(Q), 'A': len(A), 'Q2': len(Q2), 'Q_subset_A': Q <= A, 'A_subset_Q2': A <= Q2}
print(json.dumps(r)); assert r['Q_subset_A'] and r['A_subset_Q2']
