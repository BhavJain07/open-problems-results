#!/usr/bin/env python3
"""n=14, a=1 case, post-processing of one geng slice.
Input: graph6 of T = complement of H (13 vertices) that survived prune_a1 (so chi(H) >= 7 and
H contains no K_7 - e).  Keep H only if 7-edge-critical (a non-critical H contains a 7-critical
subgraph handled either at fewer edges in this enumeration or at n <= 13), then decide
2-planarity of K_1 v H exactly."""
import sys, json, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import networkx as nx
from pentcolor import colourable
from draw_enum import drawings_of
inp, outp = sys.argv[1], sys.argv[2]
res = {'slice_file': inp, 'candidates': 0, 'edge_critical': [], 'two_planar': [], 'tested': []}
for line in open(inp):
    g6 = line.strip()
    if not g6: continue
    T = nx.from_graph6_bytes(g6.encode()); H = nx.complement(T); E = list(H.edges())
    res['candidates'] += 1
    assert colourable(13, E, 6) is None
    if not all(colourable(13, [f for f in E if f != e], 6) is not None for e in E):
        continue
    res['edge_critical'].append(g6)
    GE = [(u + 1, w + 1) for u, w in E] + [(0, v) for v in range(1, 14)]
    t = time.time(); L, _ = drawings_of(14, GE, k=2, first_only=True)
    res['tested'].append({'T': g6, 'edges_G': len(GE), 'two_planar': bool(L), 'time_s': round(time.time() - t, 1)})
    if L:
        res['two_planar'].append(g6)
        json.dump(L[0].to_json(), open(__file__.rsplit('/', 2)[0] + f'/certs/a1_{res["candidates"]}_{inp.rsplit("/",1)[-1]}.json', 'w'))
json.dump(res, open(outp, 'w'))
