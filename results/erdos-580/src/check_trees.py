#!/usr/bin/env python3
"""Independent check that runs/trees<k>.txt lists every free tree on k vertices
exactly once: compare against networkx.nonisomorphic_trees (WROM algorithm).
Usage: check_trees.py runs/trees11.txt 11"""
import sys
import networkx as nx

path, k = sys.argv[1], int(sys.argv[2])
mine = []
for line in open(path):
    parts = line.split()
    g = nx.Graph()
    g.add_nodes_from(range(k))
    g.add_edges_from(tuple(map(int, e.split('-'))) for e in parts[1:])
    assert nx.is_tree(g) and g.number_of_nodes() == k
    mine.append(g)
ref = list(nx.nonisomorphic_trees(k))
assert len(ref) == len(mine), (len(ref), len(mine))
hit = [0] * len(ref)
for g in mine:
    idx = [i for i, r in enumerate(ref) if nx.faster_could_be_isomorphic(g, r) and nx.is_isomorphic(g, r)]
    assert len(idx) == 1
    hit[idx[0]] += 1
assert all(h == 1 for h in hit)
print('OK %d trees on %d vertices, bijective with networkx.nonisomorphic_trees' % (len(mine), k))
