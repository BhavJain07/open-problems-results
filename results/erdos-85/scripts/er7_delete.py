#!/usr/bin/env python3
"""Search for C4-free graphs with min degree >= 7 on n vertices obtained from the
Erdos-Renyi orthogonal polarity graph ER_7 (57 vertices, C4-free, degrees 7 and 8) by
deleting 57-n vertices and (optionally, --add) adding new edges among the remaining
vertices while staying C4-free.  SAT (pysat/CaDiCaL), lazy C4 refinement for added edges.
usage: er7_delete.py n [--add] [--timeout s]"""
import itertools, sys, argparse, time
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
ap = argparse.ArgumentParser(); ap.add_argument('n', type=int); ap.add_argument('--add', action='store_true')
ap.add_argument('--out', default=None)
a = ap.parse_args()
q = 7
pts = []
for v in itertools.product(range(q), repeat=3):
    if v == (0, 0, 0): continue
    # normalise: first nonzero coordinate = 1
    f = next(c for c in v if c)
    inv = pow(f, q - 2, q)
    w = tuple(c * inv % q for c in v)
    if w not in pts: pts.append(w)
N = len(pts); assert N == 57
E = set()
for i, j in itertools.combinations(range(N), 2):
    if sum(x * y for x, y in zip(pts[i], pts[j])) % q == 0: E.add((i, j))
adj = [set() for _ in range(N)]
for i, j in E: adj[i].add(j); adj[j].add(i)
assert all(len(adj[a_] & adj[b_]) <= 1 for a_, b_ in itertools.combinations(range(N), 2))
pool = IDPool(); cl = []
keep = {i: pool.id(('k', i)) for i in range(N)}
cl += CardEnc.equals(list(keep.values()), a.n, vpool=pool, encoding=EncType.totalizer).clauses
# symmetry: ER_7's automorphism group (PGO(3,7)) is vertex-... we do not break it.
newe = {}
if a.add:
    for i, j in itertools.combinations(range(N), 2):
        if (i, j) not in E:
            e = pool.id(('e', i, j)); newe[(i, j)] = e
            cl += [[-e, keep[i]], [-e, keep[j]]]
def ev(i, j):
    if i > j: i, j = j, i
    return newe.get((i, j))
for i in range(N):
    # if kept: (#kept old nbrs) + (#new edges) >= 7
    lits = []
    for j in adj[i]:
        t = pool.id(('ke', i, j)); cl += [[-t, keep[j]]]; lits.append(t)  # t -> keep j
    if a.add:
        lits += [ev(i, j) for j in range(N) if j != i and j not in adj[i]]
    for c in CardEnc.atleast(lits, 7, vpool=pool, encoding=EncType.seqcounter).clauses:
        cl.append(c + [-keep[i]])
S = Cadical153(bootstrap_with=cl)
it = 0; t0 = time.time()
while True:
    it += 1
    if not S.solve():
        print('UNSAT for n=%d add=%s after %d refinements (%.0fs)' % (a.n, a.add, it, time.time() - t0)); break
    m = set(l for l in S.get_model() if l > 0)
    K = [i for i in range(N) if keep[i] in m]
    G = {k: set(j for j in adj[k] if j in K) for k in K}
    added = [(i, j) for (i, j), e in newe.items() if e in m]
    for i, j in added: G[i].add(j); G[j].add(i)
    bad = None
    for x_, y_ in itertools.combinations(K, 2):
        c = G[x_] & G[y_]
        if len(c) > 1:
            c1, c2 = list(c)[:2]; bad = (x_, y_, c1, c2); break
    if bad is None:
        assert min(len(G[k]) for k in K) >= 7
        print('FOUND n=%d graph, %d added edges' % (a.n, len(added)))
        if a.out:
            ren = {k: t for t, k in enumerate(K)}
            with open(a.out, 'w') as f:
                f.write('n %d\n' % len(K))
                for k in K:
                    for j in G[k]:
                        if k < j: f.write('%d %d\n' % (ren[k], ren[j]))
        break
    x_, y_, c1, c2 = bad
    # refinement: the 4-cycle x-c1-y-c2 must be broken: some vertex dropped or some new edge absent
    cyc = [(x_, c1), (c1, y_), (y_, c2), (c2, x_)]
    clause = [-keep[v] for v in (x_, y_, c1, c2)]
    for u, w in cyc:
        e = ev(u, w)
        if e is not None: clause.append(-e)
    S.add_clause(clause)
    if it % 200 == 0: print('it', it, '%.0fs' % (time.time() - t0), flush=True)
