#!/usr/bin/env python3
"""Small 8-critical 2-planar graphs: the join cases K_a v H (see WRITEUP.md, Section 3).

Usage: small_critical.py a h emin emax   (reads graph6 of candidate H on stdin, i.e. the
       output of  geng -c -d(7-a) h emin:emax | kcol g6 (7-a)  = graphs with chi >= 8-a)
For every H: keep it only if it is (8-a)-critical (every edge deletion is (7-a)-colourable;
a non-critical H contains a critical H' that is handled at its own size).  Then
  * if K_a v H contains K_8 - e  (H has 8-a vertices spanning >= C(8-a,2)-1 edges)
    -> not 2-planar (Lemma 1);
  * otherwise decide 2-planarity of K_a v H exactly with draw_enum.drawings_of.
Prints a JSON summary.
"""
import sys, json, itertools, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import networkx as nx
from pentcolor import colourable
from draw_enum import drawings_of

a, h, emin, emax = map(int, sys.argv[1:5])
need = 8 - a
summary = {'a': a, 'h': h, 'edge_range': [emin, emax], 'chi_ge_need': 0, 'critical': 0,
           'contain_K8minus': 0, 'tested_2planar': [], 'two_planar_found': []}
t0 = time.time()
for line in sys.stdin:
    g6 = line.strip()
    if not g6:
        continue
    H = nx.from_graph6_bytes(g6.encode())
    E = list(H.edges())
    assert colourable(h, E, need - 1) is None
    summary['chi_ge_need'] += 1
    if not all(colourable(h, [f for f in E if f != e], need - 1) is not None for e in E):
        continue
    summary['critical'] += 1
    s = need
    if any(H.subgraph(S).number_of_edges() >= s * (s - 1) // 2 - 1 for S in itertools.combinations(range(h), s)):
        summary['contain_K8minus'] += 1
        continue
    n = a + h
    GE = [(u + a, v + a) for u, v in E] + list(itertools.combinations(range(a), 2)) + \
         [(x, v) for x in range(a) for v in range(a, n)]
    L, order = drawings_of(n, GE, k=2, first_only=True)
    summary['tested_2planar'].append({'H': g6, 'edges_G': len(GE), 'two_planar': bool(L)})
    if L:
        summary['two_planar_found'].append(g6)
        json.dump(L[0].to_json(), open(f'certs/join_K{a}_{g6}.json', 'w'))
summary['time_s'] = round(time.time() - t0, 1)
print(json.dumps(summary))
