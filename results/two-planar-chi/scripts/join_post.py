#!/usr/bin/env python3
"""Generic post-processing of one pruned-geng slice for the case G = K_a v H.
Input: graph6 of T = complement of H (survivors of prune_gen.c, so chi(H) > 7-a and H has
no K_{8-a} - e).  Keeps H only if (8-a)-edge-critical, then decides 2-planarity of K_a v H.
Usage: join_post.py a infile outfile"""
import sys, json, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import networkx as nx
from pentcolor import colourable
from draw_enum import drawings_of
a, inp, outp = int(sys.argv[1]), sys.argv[2], sys.argv[3]
K = 7 - a
res = {'a': a, 'slice_file': inp, 'candidates': 0, 'edge_critical': [], 'two_planar': [], 'tested': []}
for line in open(inp):
    g6 = line.strip()
    if not g6: continue
    T = nx.from_graph6_bytes(g6.encode()); H = nx.complement(T); h = H.number_of_nodes(); E = list(H.edges())
    res['candidates'] += 1
    assert colourable(h, E, K) is None
    if not all(colourable(h, [f for f in E if f != e], K) is not None for e in E):
        continue
    res['edge_critical'].append(g6)
    GE = [(u + a, w + a) for u, w in E] + [(x, y) for x in range(a) for y in range(x + 1, a)] + \
         [(x, v) for x in range(a) for v in range(a, a + h)]
    t = time.time(); L, _ = drawings_of(a + h, GE, k=2, first_only=True)
    res['tested'].append({'T': g6, 'edges_G': len(GE), 'two_planar': bool(L), 'time_s': round(time.time() - t, 1)})
    if L:
        res['two_planar'].append(g6)
        json.dump(L[0].to_json(), open(__file__.rsplit('/', 2)[0] + f'/certs/join_a{a}_{len(res["two_planar"])}_{inp.rsplit("/",1)[-1]}.json', 'w'))
json.dump(res, open(outp, 'w'))
