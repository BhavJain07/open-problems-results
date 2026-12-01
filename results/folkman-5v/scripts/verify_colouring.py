#!/usr/bin/env python3
"""Independent checker: verify_colouring.py G.edges G.col
Checks that G.col colours exactly the edges of G and that no triangle of G is monochromatic
(so G does NOT arrow (3,3)^e).  Uses no code shared with the CNF generator."""
import sys, itertools
lines = open(sys.argv[1]).read().split('\n')
n, m = map(int, lines[0].split())
E = set()
for l in lines[1:]:
    if l.strip():
        u, v = map(int, l.split()); assert u != v and 0 <= u < n and 0 <= v < n
        E.add(frozenset((u, v)))
assert len(E) == m
col = {}
for l in open(sys.argv[2]):
    if l.strip():
        u, v, c = l.split(); e = frozenset((int(u), int(v))); assert c in 'RB' and e not in col; col[e] = c
assert set(col) == E, 'colouring does not match edge set'
nbr = {x: set() for x in range(n)}
for e in E:
    u, v = tuple(e); nbr[u].add(v); nbr[v].add(u)
tri = mono = 0
for u in range(n):
    for v, w in itertools.combinations(sorted(x for x in nbr[u] if x > u), 2):
        if w in nbr[v]:
            tri += 1
            if col[frozenset((u, v))] == col[frozenset((u, w))] == col[frozenset((v, w))]: mono += 1
print('%s: n=%d m=%d triangles=%d monochromatic=%d -> %s' % (sys.argv[1], n, m, tri, mono,
      'VALID good colouring (does not arrow)' if mono == 0 else 'INVALID'))
sys.exit(0 if mono == 0 else 1)
