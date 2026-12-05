#!/usr/bin/env python3
"""Induced subgraphs of polarity graphs with min degree >= k.
usage: polar_delete.py q kind n k -o out.cnf   (writes CNF; var i+1 = 'vertex i kept')
A model gives an n-vertex C4-free graph with delta >= k (induced subgraph of ER_q).
--fix v : symmetry hint, force vertex v kept (only use when sound, e.g. for SAT search only)."""
import sys, argparse
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from polar import polarity_graph
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

ap = argparse.ArgumentParser()
ap.add_argument('q', type=int); ap.add_argument('kind'); ap.add_argument('n', type=int); ap.add_argument('k', type=int)
ap.add_argument('-o', required=True)
ap.add_argument('--decode', default=None, help='kissat output file to decode into an edge list')
a = ap.parse_args()
N, adj, ab = polarity_graph(a.q, a.kind)
if a.decode:
    pos = set()
    for line in open(a.decode):
        if line.startswith('v'):
            pos |= {int(t) for t in line.split()[1:] if int(t) > 0}
    keep = [i for i in range(N) if i + 1 in pos]
    idx = {v: j for j, v in enumerate(keep)}
    E = [(idx[i], idx[j]) for i in keep for j in adj[i] if j in idx and i < j]
    deg = [0] * len(keep)
    for i, j in E: deg[i] += 1; deg[j] += 1
    print('n', len(keep), 'edges', len(E), 'mindeg', min(deg), 'maxdeg', max(deg))
    with open(a.o, 'w') as f:
        f.write('%d %d\n' % (len(keep), len(E)))
        for i, j in E: f.write('%d %d\n' % (i, j))
    sys.exit()
pool = IDPool(start_from=N + 1)
cl = []
cl += CardEnc.equals(lits=list(range(1, N + 1)), bound=a.n, vpool=pool, encoding=EncType.totalizer).clauses
for i in range(N):
    nb = [j + 1 for j in adj[i]]
    if len(nb) < a.k:
        cl.append([-(i + 1)]); continue
    # kept -> at least k kept neighbours  <=>  kept -> at most deg-k deleted neighbours
    for c in CardEnc.atmost(lits=[-l for l in nb], bound=len(nb) - a.k, vpool=pool, encoding=EncType.seqcounter).clauses:
        cl.append(c + [-(i + 1)])
with open(a.o, 'w') as f:
    f.write('p cnf %d %d\n' % (pool.top, len(cl)))
    for c in cl: f.write(' '.join(map(str, c)) + ' 0\n')
print('vars', pool.top, 'clauses', len(cl), file=sys.stderr)
