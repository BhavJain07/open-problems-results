#!/usr/bin/env python3
"""complete.py base.graph k D r out.cnf : CNF for a C4-free graph on the same vertex set with
min degree >= k, max degree <= D, containing all but at most r edges of the base graph
(any new edges allowed).  --decode model.out writes the graph."""
import sys, itertools, argparse
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
ap = argparse.ArgumentParser(); ap.add_argument('base'); ap.add_argument('k', type=int); ap.add_argument('D', type=int)
ap.add_argument('r', type=int); ap.add_argument('out'); ap.add_argument('--decode')
a = ap.parse_args()
L = open(a.base).read().split(); n = int(L[0]); m = int(L[1])
E = {(min(int(L[2+2*i]), int(L[3+2*i])), max(int(L[2+2*i]), int(L[3+2*i]))) for i in range(m)}
pool = IDPool()
def x(i, j): return pool.id((min(i, j), max(i, j)))
for i, j in itertools.combinations(range(n), 2): x(i, j)
if a.decode:
    pos = set()
    for line in open(a.decode):
        if line.startswith('v'): pos |= {int(t) for t in line.split()[1:] if int(t) > 0}
    F = [(i, j) for i, j in itertools.combinations(range(n), 2) if x(i, j) in pos]
    with open(a.out, 'w') as f:
        f.write('%d %d\n' % (n, len(F)))
        for i, j in F: f.write('%d %d\n' % (i, j))
    print('decoded', n, len(F)); sys.exit()
cl = []
for q in itertools.combinations(range(n), 4):
    p0, p1, p2, p3 = q
    for (s, t, u, v) in ((p0, p1, p2, p3), (p0, p1, p3, p2), (p0, p2, p1, p3)):
        cl.append([-x(s, t), -x(t, u), -x(u, v), -x(v, s)])
for i in range(n):
    lits = [x(i, j) for j in range(n) if j != i]
    cl += CardEnc.atleast(lits, a.k, vpool=pool, encoding=EncType.seqcounter).clauses
    cl += CardEnc.atmost(lits, a.D, vpool=pool, encoding=EncType.seqcounter).clauses
if a.r == 0:
    cl += [[x(i, j)] for i, j in E]
else:
    cl += CardEnc.atmost([-x(i, j) for i, j in E], a.r, vpool=pool, encoding=EncType.seqcounter).clauses
with open(a.out, 'w') as f:
    f.write('p cnf %d %d\n' % (pool.top, len(cl)))
    for c in cl: f.write(' '.join(map(str, c)) + ' 0\n')
print('base edges', len(E), 'vars', pool.top, 'clauses', len(cl), file=sys.stderr)
