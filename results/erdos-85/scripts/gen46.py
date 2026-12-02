#!/usr/bin/env python3
"""n = 46, delta >= 7, C4-free, CASE t = 3 (every vertex lies in exactly 3 triangles; see LEMMA.md Lemma 2).

Adjacency variables x(i,j), i<j, numbered 1..1035 in the order (0,1),(0,2),...  (same as gen.py).
Structure fixed WLOG (relabelling):
  vertex 0; N(0) = {1..7}; triangles 0-1-2, 0-3-4, 0-5-6; 7 = M(0) (non-triangle edge).
  u = 1..6: N(u) = {0, partner(u)} + block A_u (5 vertices); u = 7: N(7) = {0} + A_7 (6 vertices).
  A_1..A_6 = 8..37 (5 each), A_7 = 38..43, D = {44, 45} (the two vertices at distance 3 from 0).
  Inside A_u (u<=6): edges A[0]A[1], A[2]A[3] (triangles with u), A[4] = M(u); no other edges.
  Inside A_7: edges A[0]A[1], A[2]A[3], A[4]A[5]; no other edges.
Constraints: all C4 clauses; every degree exactly 7; perfect matching M of non-triangle edges:
  m(a,b) -> x(a,b); exactly one m per vertex; m(a,b) -> a,b have no common neighbour;
  x(a,b) and not m(a,b) -> some z with x(a,z), x(b,z)  (every non-M edge lies in a triangle).
Symmetry breaking (optional --sym): lex-leader constraints  x <=lex g(x)  on a prefix of a fixed
variable order, for a set of permutations g of the structure-preserving group (block-pair
permutations/swaps, swap of D, matching automorphisms inside blocks).  Sound for any subset.
"""
import itertools, sys, argparse
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

ap = argparse.ArgumentParser()
ap.add_argument('--sym', action='store_true')
ap.add_argument('--prefix', type=int, default=400)
ap.add_argument('--nomatch', action='store_true', help='omit the M / triangle-cover constraints')
ap.add_argument('--weaken', action='store_true', help='TEST ONLY: drop C4 clauses whose 4 vertices all lie in H = 8..45 (group-invariant relaxation)')
ap.add_argument('--dump-group', default=None, help='TEST: write the lex group elements and variable order (python repr) to this file')
ap.add_argument('-o', default='-')
a = ap.parse_args()
n = 46
pool = IDPool()
def x(i, j):
    if i > j: i, j = j, i
    return pool.id(('x', i, j))
for i in range(n):
    for j in range(i + 1, n): x(i, j)
cl = []
def fix(i, j, v): cl.append([x(i, j)] if v else [-x(i, j)])

for q in itertools.combinations(range(n), 4):
    a0, b0, c0, d0 = q
    if a.weaken and min(q) >= 8: continue
    for (p, r, s, t) in ((a0, b0, c0, d0), (a0, b0, d0, c0), (a0, c0, b0, d0)):
        cl.append([-x(p, r), -x(r, s), -x(s, t), -x(t, p)])
for i in range(n):
    lits = [x(i, j) for j in range(n) if j != i]
    cl += CardEnc.equals(lits=lits, bound=7, vpool=pool, encoding=EncType.seqcounter).clauses

U = list(range(1, 8)); partner = {1: 2, 2: 1, 3: 4, 4: 3, 5: 6, 6: 5}
blocks = [list(range(8 + 5 * b, 13 + 5 * b)) for b in range(6)] + [list(range(38, 44))]
D = [44, 45]
for j in range(1, n): fix(0, j, j in U)
for u in U:
    for w in range(1, n):
        if w == u: continue
        if w in U: fix(u, w, partner.get(u) == w)
        else: fix(u, w, w in blocks[u - 1])
for bi, B in enumerate(blocks):
    edges = {(B[0], B[1]), (B[2], B[3])} | ({(B[4], B[5])} if bi == 6 else set())
    for p, q in itertools.combinations(B, 2): fix(p, q, (p, q) in edges)

if not a.nomatch:
    def m(i, j):
        if i > j: i, j = j, i
        return pool.id(('m', i, j))
    for i, j in itertools.combinations(range(n), 2):
        cl.append([-m(i, j), x(i, j)])
        for z in range(n):
            if z not in (i, j): cl.append([-m(i, j), -x(i, z), -x(j, z)])
        # non-M edge lies in a triangle
        ts = []
        for z in range(n):
            if z in (i, j): continue
            t = pool.id(('t', i, j, z)); ts.append(t)
            cl += [[-t, x(i, z)], [-t, x(j, z)]]
        cl.append([-x(i, j), m(i, j)] + ts)
    for i in range(n):
        cl += CardEnc.equals(lits=[m(i, j) for j in range(n) if j != i], bound=1, vpool=pool, encoding=EncType.seqcounter).clauses
    cl.append([m(0, 7)])
    for u in range(1, 7): cl.append([m(u, blocks[u - 1][4])])

def lex_le(X, Y):
    """X <=lex Y."""
    e = pool.id(('lx', len(cl))); cl.append([e])
    for i in range(len(X)):
        cl.append([-e, -X[i], Y[i]])
        if i + 1 < len(X):
            e2 = pool.id(('lx', len(cl), i))
            cl.append([-e, X[i], Y[i], e2]); cl.append([-e, -X[i], -Y[i], e2]); e = e2

if a.sym:
    # variable order: A_7 x A_1..A_6, then D rows, then everything else among H
    H = list(range(8, 46))
    order = [(p, q) for p in blocks[6] for b in range(6) for q in blocks[b]]
    order += [(d, q) for d in D for q in range(8, 44)] + [(44, 45)]
    seen = set(order)
    order += [(p, q) for p, q in itertools.combinations(H, 2) if (p, q) not in seen and (q, p) not in seen]
    order = order[:a.prefix]
    def apply(perm, pr):
        p, q = pr; return (perm[p], perm[q])
    def ident():
        return list(range(n))
    gens = []
    # block-pair group: permutations of the 3 pairs and swaps inside pairs (u's move with blocks)
    for pp in itertools.permutations(range(3)):
        for fl in itertools.product([0, 1], repeat=3):
            for ds in (0, 1):
                g = ident()
                for r in range(3):
                    for s in range(2):
                        src = 2 * r + s; dst = 2 * pp[r] + (s ^ fl[r])
                        g[1 + src] = 1 + dst
                        for t in range(5): g[blocks[src][t]] = blocks[dst][t]
                if ds: g[44], g[45] = 45, 44
                if g != ident(): gens.append(g)
    # matching automorphisms inside blocks
    for bi, B in enumerate(blocks):
        npairs = 3 if bi == 6 else 2
        g = ident(); g[B[0]], g[B[1]] = B[1], B[0]; gens.append(g)
        for r in range(npairs - 1):
            g = ident()
            g[B[2 * r]], g[B[2 * r + 2]] = B[2 * r + 2], B[2 * r]
            g[B[2 * r + 1]], g[B[2 * r + 3]] = B[2 * r + 3], B[2 * r + 1]
            gens.append(g)
    for g in gens:
        X = [x(*pr) for pr in order]
        Y = [x(*apply(g, pr)) for pr in order]
        lex_le(X, Y)
    print('c %d lex constraints, prefix %d' % (len(gens), len(order)), file=sys.stderr)
    if a.dump_group:
        open(a.dump_group, 'w').write(repr({'gens': gens, 'order': order}))

out = sys.stdout if a.o == '-' else open(a.o, 'w')
out.write('c n=46 k=7 case t=3 (gen46.py) sym=%s\n' % a.sym)
out.write('p cnf %d %d\n' % (pool.top, len(cl)))
for c in cl: out.write(' '.join(map(str, c)) + ' 0\n')
