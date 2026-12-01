#!/usr/bin/env python3
"""n=13 case: G = K_2 v H, H 6-chromatic on 11 vertices (29..31 edges, delta>=5).
Checks (i) chi(H)=6 exactly, (ii) whether H contains K_6^- (then G contains K_8^-, not 2-planar)."""
import sys, itertools, networkx as nx
sys.path.insert(0, 'scripts')
from pentcolor import colourable
res = {'total': 0, 'contains_K6minus': 0, 'free': []}
for line in open(sys.argv[1]):
    g = nx.from_graph6_bytes(line.strip().encode())
    n = g.number_of_nodes(); E = list(g.edges())
    assert colourable(n, E, 5) is None and colourable(n, E, 6) is not None
    res['total'] += 1
    found = any(g.subgraph(S).number_of_edges() >= 14 for S in itertools.combinations(range(n), 6))
    if found: res['contains_K6minus'] += 1
    else: res['free'].append(line.strip())
print(res)
