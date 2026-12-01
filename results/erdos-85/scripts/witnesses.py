#!/usr/bin/env python3
"""Explicit witnesses: Hoffman-Singleton graph (n=50, 7-regular, girth 5) and a
48-vertex C4-free graph with min degree 7 obtained from it (delete an edge's two
endpoints, add a C4-free perfect matching on the 12 vertices that dropped to degree 6).
Writes results/hs50.txt and results/w48.txt; verify with scripts/verify.py."""
import itertools, os, sys
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results')

def hoffman_singleton():
    # Robertson's construction: pentagons P_h and pentagrams Q_i, h,i in Z5;
    # vertex (P,h,j) ~ (P,h,j+-1), (Q,i,j) ~ (Q,i,j+-2), (P,h,j) ~ (Q,i,h*i+j).
    V = [('P', h, j) for h in range(5) for j in range(5)] + [('Q', i, j) for i in range(5) for j in range(5)]
    idx = {v: t for t, v in enumerate(V)}
    E = set()
    for h in range(5):
        for j in range(5):
            E.add(frozenset((idx[('P', h, j)], idx[('P', h, (j + 1) % 5)])))
            E.add(frozenset((idx[('Q', h, j)], idx[('Q', h, (j + 2) % 5)])))
            for i in range(5):
                E.add(frozenset((idx[('P', h, j)], idx[('Q', i, (h * i + j) % 5)])))
    return 50, E

def c4free(n, E):
    adj = [set() for _ in range(n)]
    for e in E:
        a, b = tuple(e); adj[a].add(b); adj[b].add(a)
    return all(len(adj[a] & adj[b]) <= 1 for a, b in itertools.combinations(range(n), 2)), adj

def write(fn, n, E):
    with open(fn, 'w') as f:
        f.write('n %d\n' % n)
        for e in sorted(tuple(sorted(e)) for e in E):
            f.write('%d %d\n' % e)

n, E = hoffman_singleton()
ok, adj = c4free(n, E)
assert ok and all(len(s) == 7 for s in adj)
write(os.path.join(OUT, 'hs50.txt'), n, E)

# 48 vertices: delete endpoints of edge (x,y); add edges among the degree-6 vertices
x = 0; y = min(adj[0])
keep = [v for v in range(n) if v not in (x, y)]
ren = {v: t for t, v in enumerate(keep)}
E48 = {frozenset((ren[a], ren[b])) for a, b in (tuple(e) for e in E) if x not in (a, b) and y not in (a, b)}
_, adj48 = c4free(48, E48)
low = [v for v in range(48) if len(adj48[v]) < 7]
cand = [(a, b) for a, b in itertools.combinations(low, 2) if b not in adj48[a]]
pool = IDPool(); cl = []
ev = {p: pool.id(p) for p in cand}
for v in low:
    lits = [ev[p] for p in cand if v in p]
    cl += CardEnc.atleast(lits, 1, vpool=pool, encoding=EncType.seqcounter).clauses
# C4-freeness of the new graph, lazily (CEGAR)
s = Cadical153(bootstrap_with=cl)
while s.solve():
    m = set(l for l in s.get_model() if l > 0)
    add = {frozenset(p) for p in cand if ev[p] in m}
    G = E48 | add
    ok, A = c4free(48, G)
    if ok:
        assert min(len(t) for t in A) >= 7
        write(os.path.join(OUT, 'w48.txt'), 48, G); print('w48 found:', len(add), 'added edges'); break
    # block: find a C4 and forbid its new edges
    for a, b in itertools.combinations(range(48), 2):
        com = A[a] & A[b]
        if len(com) > 1:
            c, d = list(com)[:2]
            cyc = [frozenset((a, c)), frozenset((c, b)), frozenset((b, d)), frozenset((d, a))]
            newe = [e for e in cyc if e in add]
            s.add_clause([-ev[tuple(sorted(e))] for e in newe]); break
else:
    print('no 48-vertex witness from this deletion')
print('hs50 written')
