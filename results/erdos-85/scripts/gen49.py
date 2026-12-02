#!/usr/bin/env python3
"""n = 49, delta >= 7, C4-free, CASE s = 1 (exactly one vertex of degree 8; the case s >= 3
is refuted separately, results/cert/s3).  See LEMMA.md.

Labels: v = 0 (degree 8); u = 1..8 with N(0) = {1..8}, matching 1-2, 3-4, 5-6, 7-8;
block A_b (b = 0..7) = {9+5b, ..., 13+5b} = N(u_{b+1}) \\ N[0]; partner block of b is b^1.
Every vertex other than 0 has degree exactly 7 (s = 1).
CASE (--mvec m_0..m_7, each in {0,1,2}): block b spans exactly m_b internal edges; by relabelling
inside each block (allowed: blocks are only constrained up to internal order) these are
(A[0],A[1]) if m>=1 and (A[2],A[3]) if m=2; no other internal edges.
Symmetry breaking (--sym): lex-leader constraints  x <=lex g(x)  on a prefix of a fixed variable
order, for: every element of the block-pair group (order 384: permute the 4 pairs, swap inside
pairs; u's move with their blocks) that fixes the m-vector, and every non-identity permutation
inside a block that preserves its canonical internal matching (all of them for m=1,2; the 10
transpositions for m=0).  The lex-leader of the orbit under the generated group satisfies all of
these, so the constraints are sound.
"""
import itertools, sys, argparse
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

ap = argparse.ArgumentParser()
ap.add_argument('--mvec', required=True)
ap.add_argument('--sym', action='store_true')
ap.add_argument('--prefix', type=int, default=400)
ap.add_argument('--weaken', action='store_true', help='TEST ONLY: drop C4 clauses with all 4 vertices in H')
ap.add_argument('--dump-group', default=None)
ap.add_argument('--extra-rand', type=int, default=0, help='append lex constraints for this many random elements of the generated group (sound; appended after all other clauses)')
ap.add_argument('--seed', type=int, default=1)
ap.add_argument('--emin', type=int, default=0, help='CASE: every pair of non-partner blocks spans >= emin edges (block-pair-invariant)')
ap.add_argument('-o', default='-')
a = ap.parse_args()
mv = [int(c) for c in a.mvec]; assert len(mv) == 8 and all(c in (0, 1, 2) for c in mv)
n = 49
pool = IDPool()
def x(i, j):
    if i > j: i, j = j, i
    return pool.id(('x', i, j))
for i in range(n):
    for j in range(i + 1, n): x(i, j)
cl = []
def fix(i, j, v): cl.append([x(i, j)] if v else [-x(i, j)])
for q in itertools.combinations(range(n), 4):
    if a.weaken and min(q) >= 9: continue
    a0, b0, c0, d0 = q
    for (p, r, s, t) in ((a0, b0, c0, d0), (a0, b0, d0, c0), (a0, c0, b0, d0)):
        cl.append([-x(p, r), -x(r, s), -x(s, t), -x(t, p)])
for i in range(1, n):
    lits = [x(i, j) for j in range(n) if j != i]
    cl += CardEnc.equals(lits=lits, bound=7, vpool=pool, encoding=EncType.seqcounter).clauses
U = list(range(1, 9)); partner = {u: (u + 1 if u % 2 else u - 1) for u in U}
blocks = [list(range(9 + 5 * b, 14 + 5 * b)) for b in range(8)]
for j in range(1, n): fix(0, j, j in U)
for u in U:
    for w in range(1, n):
        if w == u: continue
        if w in U: fix(u, w, partner[u] == w)
        else: fix(u, w, w in blocks[u - 1])
for b, B in enumerate(blocks):
    E = set()
    if mv[b] >= 1: E.add((B[0], B[1]))
    if mv[b] == 2: E.add((B[2], B[3]))
    for p, q in itertools.combinations(B, 2): fix(p, q, (p, q) in E)
# implied slot clauses: every H vertex has at most one empty slot (own block + 6 non-partner blocks)
for b, B in enumerate(blocks):
    slots = [c for c in range(8) if c != (b ^ 1)]
    for w in B:
        sl = [[x(w, y) for y in blocks[c] if y != w] for c in slots]
        for S, T in itertools.combinations(sl, 2): cl.append(S + T)

if a.emin:
    for b in range(8):
        for c in range(b + 1, 8):
            if c == (b ^ 1): continue
            E = [x(p, q) for p in blocks[b] for q in blocks[c]]
            cl += CardEnc.atleast(lits=E, bound=a.emin, vpool=pool, encoding=EncType.seqcounter).clauses

def lex_le(X, Y):
    e = pool.id(('lx', len(cl))); cl.append([e])
    for i in range(len(X)):
        cl.append([-e, -X[i], Y[i]])
        if i + 1 < len(X):
            e2 = pool.id(('lx', len(cl), i))
            cl.append([-e, X[i], Y[i], e2]); cl.append([-e, -X[i], -Y[i], e2]); e = e2

gens = []
if a.sym:
    order = []
    for b in range(8):
        for c in range(b + 1, 8):
            if c == (b ^ 1): continue
            order += [(p, q) for p in blocks[b] for q in blocks[c]]
    order = order[:a.prefix]
    ident = list(range(n))
    for pp in itertools.permutations(range(4)):
        for fl in itertools.product([0, 1], repeat=4):
            g = list(ident)
            for r in range(4):
                for s in range(2):
                    src = 2 * r + s; dst = 2 * pp[r] + (s ^ fl[r])
                    g[1 + src] = 1 + dst
                    for t in range(5): g[blocks[src][t]] = blocks[dst][t]
            if g == ident: continue
            # must preserve the m-vector: block src goes to dst, need mv[src] == mv[dst]
            if all(mv[(g[blocks[b][0]] - 9) // 5] == mv[b] for b in range(8)): gens.append(g)
    for b, B in enumerate(blocks):
        if mv[b] == 0:
            perms = []
            for i, j in itertools.combinations(range(5), 2):
                pr = list(range(5)); pr[i], pr[j] = j, i; perms.append(pr)
        else:
            E = {(0, 1)} | ({(2, 3)} if mv[b] == 2 else set())
            perms = []
            for pr in itertools.permutations(range(5)):
                if list(pr) == list(range(5)): continue
                if {tuple(sorted((pr[i], pr[j]))) for i, j in E} == E: perms.append(list(pr))
        for pr in perms:
            g = list(ident)
            for t in range(5): g[B[t]] = B[pr[t]]
            gens.append(g)
    for g in gens:
        lex_le([x(*pq) for pq in order], [x(g[p], g[q]) for p, q in order])
    if a.extra_rand:
        import random
        rnd = random.Random(a.seed)
        # random products of the listed generators (each is a group element)
        def compose(g, h):  # (g o h)(i) = g[h[i]]
            return [g[h[i]] for i in range(n)]
        extra = []
        for _ in range(a.extra_rand):
            g = list(ident)
            for _ in range(rnd.randint(2, 12)): g = compose(rnd.choice(gens), g)
            if g != ident: extra.append(g)
        for g in extra:
            lex_le([x(*pq) for pq in order], [x(g[p], g[q]) for p, q in order])
        gens = gens + extra
    if a.dump_group: open(a.dump_group, 'w').write(repr({'gens': gens, 'order': order}))
    print('c mvec %s: %d lex constraints, prefix %d' % (a.mvec, len(gens), len(order)), file=sys.stderr)
out = sys.stdout if a.o == '-' else open(a.o, 'w')
out.write('c n=49 k=7 case s=1 mvec=%s (gen49.py) sym=%s\n' % (a.mvec, a.sym))
out.write('p cnf %d %d\n' % (pool.top, len(cl)))
for c in cl: out.write(' '.join(map(str, c)) + ' 0\n')
