#!/usr/bin/env python3
"""EXPERIMENTAL generator (calibration only, not audited) for the anchored formulas of f51/PLAN.md.

C4-free graph on n vertices, delta >= 7, Delta <= 8, edge-minimal (no edge joins two degree-8
vertices), anchored at a degree-8 vertex 0 with t matched pairs in N(0) (all u in N(0) have degree 7):
  N(0) = {1..8}; pairs (1,2),...,(2t-1,2t) are edges; u_b = b+1.
  B_b = N(u_b) \\ N[0]: size 5 if u_b matched, 6 if unmatched; consecutive from 9.
  D = the remaining n-9-sum|B_b| vertices (distance >= 3 from 0).
Case vector --mvec: number of internal edges of each block (canonical positions (0,1),(2,3),(4,5)).
--s1: every vertex other than 0 has degree exactly 7.
--sym: lex-leader constraints (one variable order) for: block-pair moves of matched pairs (permute
pairs, flip inside pairs), permutations of the unmatched u's (equal block sizes), each restricted to
elements preserving the m-vector; in-block permutations preserving the canonical internal matching;
transpositions of D.  All fix the fixed part, so the descent argument of the paper applies.
--cube "w:b=pos,..." : cube literals (for sampling), see sample.py.
With n=49, t=4 and --s1 this is the gen49.py formula (up to clause order, with slot clauses)."""
import itertools, sys, argparse
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

ap = argparse.ArgumentParser()
ap.add_argument('n', type=int); ap.add_argument('t', type=int)
ap.add_argument('--mvec', required=True)
ap.add_argument('--s1', action='store_true')
ap.add_argument('--sym', action='store_true')
ap.add_argument('--prefix', type=int, default=400)
ap.add_argument('--alltri8', action='store_true', help='CASE B: every edge at a degree-8 vertex lies in a triangle')
ap.add_argument('--h8', default='', help='comma list of vertices forced to degree 8')
ap.add_argument('--units', default='', help='extra unit literals as i-j or -i-j, comma separated')
ap.add_argument('-o', default='-')
a = ap.parse_args()
n, t = a.n, a.t
U = list(range(1, 9)); matched = set(range(1, 2 * t + 1))
partner = {u: (u + 1 if u % 2 else u - 1) for u in matched}
sizes = [5 if (b + 1) in matched else 6 for b in range(8)]
blocks = []; pos = 9
for b in range(8): blocks.append(list(range(pos, pos + sizes[b]))); pos += sizes[b]
Dset = list(range(pos, n)); assert len(Dset) >= 0, 'negative D'
mv = [int(c) for c in a.mvec]; assert len(mv) == 8
for b in range(8): assert 0 <= mv[b] <= sizes[b] // 2
blk = {}
for b, B in enumerate(blocks):
    for w in B: blk[w] = b
pb = {b: (partner[b + 1] - 1 if (b + 1) in matched else None) for b in range(8)}

pool = IDPool()
def x(i, j):
    if i > j: i, j = j, i
    return pool.id(('x', i, j))
for i in range(n):
    for j in range(i + 1, n): x(i, j)
h = {i: pool.id(('h', i)) for i in range(9, n)}
cl = []
def fix(i, j, v): cl.append([x(i, j)] if v else [-x(i, j)])
for q in itertools.combinations(range(n), 4):
    p0, p1, p2, p3 = q
    for (p, r, s, u) in ((p0, p1, p2, p3), (p0, p1, p3, p2), (p0, p2, p1, p3)):
        cl.append([-x(p, r), -x(r, s), -x(s, u), -x(u, p)])
# fixed rows
for j in range(1, n): fix(0, j, j in U)
for u in U:
    for w in range(1, n):
        if w == u: continue
        if w in U: fix(u, w, w in matched and u in matched and partner[u] == w)
        else: fix(u, w, w in blocks[u - 1])
for b, B in enumerate(blocks):
    E = {(B[2 * r], B[2 * r + 1]) for r in range(mv[b])}
    for p, q in itertools.combinations(B, 2): fix(p, q, (p, q) in E)
# degrees 7..8, h = degree-8 indicator, edge-minimality
for i in range(9, n):
    lits = [x(i, j) for j in range(n) if j != i]
    cl += CardEnc.atleast(lits, 7, vpool=pool, encoding=EncType.seqcounter).clauses
    if a.s1:
        cl += CardEnc.atmost(lits, 7, vpool=pool, encoding=EncType.seqcounter).clauses
        cl.append([-h[i]])
    else:
        cl += CardEnc.atmost(lits, 8, vpool=pool, encoding=EncType.seqcounter).clauses
        for c in CardEnc.atmost(lits, 7, vpool=pool, encoding=EncType.seqcounter).clauses:
            cl.append(c + [h[i]])
for i in range(9, n):
    for j in range(i + 1, n):
        cl.append([-h[i], -h[j], -x(i, j)])
if a.alltri8:
    for i in range(9, n):
        for j in range(1, n):
            if j == i: continue
            zs = []
            for z in range(n):
                if z in (i, j): continue
                tz = pool.id(('tri', i, j, z)); zs.append(tz)
                cl.append([-tz, x(i, z)]); cl.append([-tz, x(j, z)])
            cl.append([-h[i], -x(i, j)] + zs)
# slot clauses: w has at most one neighbour per slot (implied by C4) and needs >= need filled slots
def slots_of(w):
    if w in blk:
        b = blk[w]
        S = [[y for y in blocks[b] if y != w]] + [blocks[c] for c in range(8) if c != b and c != pb[b]]
        base = 1  # u_b
    else:
        S = [blocks[c] for c in range(8)]; base = 0
    S += [[d] for d in Dset if d != w]
    return S, base
for w in range(9, n):
    S, base = slots_of(w)
    need = 7 - base; maxempty = len(S) - need
    if maxempty < 0: cl.append([]); continue
    for comb in itertools.combinations(range(len(S)), maxempty + 1):
        cl.append([x(w, y) for c in comb for y in S[c]])
for v_ in filter(None, a.h8.split(',')):
    lits_ = [x(int(v_), j) for j in range(n) if j != int(v_)]
    cl += CardEnc.atleast(lits_, 8, vpool=pool, encoding=EncType.seqcounter).clauses
for lit in filter(None, a.units.split(',')):
    neg = lit.startswith('-'); i, j = map(int, lit.lstrip('-').split('-'))
    cl.append([-x(i, j)] if neg else [x(i, j)])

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
            if c == pb[b]: continue
            order += [(p, q) for p in blocks[b] for q in blocks[c]]
    order = order[:a.prefix]
    order += [(d, y) for d in Dset for b in range(8) for y in blocks[b]] + list(itertools.combinations(Dset, 2))
    ident = list(range(n))
    npairs = t; unm = [b for b in range(8) if (b + 1) not in matched]
    for pp in itertools.permutations(range(npairs)):
        for fl in itertools.product([0, 1], repeat=npairs):
            for up in itertools.permutations(unm):
                g = list(ident); bmap = {}
                for r in range(npairs):
                    for s_ in range(2):
                        bmap[2 * r + s_] = 2 * pp[r] + (s_ ^ fl[r])
                for i_, b in enumerate(unm): bmap[b] = up[i_]
                for src, dst in bmap.items():
                    g[1 + src] = 1 + dst
                    for q in range(sizes[src]): g[blocks[src][q]] = blocks[dst][q]
                if g == ident: continue
                if all(mv[bmap[b]] == mv[b] for b in range(8)): gens.append(g)
    for b, B in enumerate(blocks):
        k_ = len(B); E = {(2 * r, 2 * r + 1) for r in range(mv[b])}
        if mv[b] == 0:
            perms = []
            for i_, j_ in itertools.combinations(range(k_), 2):
                pr = list(range(k_)); pr[i_], pr[j_] = j_, i_; perms.append(pr)
        else:
            perms = [list(pr) for pr in itertools.permutations(range(k_)) if list(pr) != list(range(k_))
                     and {tuple(sorted((pr[i_], pr[j_]))) for i_, j_ in E} == E]
        for pr in perms:
            g = list(ident)
            for q in range(k_): g[B[q]] = B[pr[q]]
            gens.append(g)
    for i_, j_ in itertools.combinations(Dset, 2):
        g = list(ident); g[i_], g[j_] = j_, i_; gens.append(g)
    for g in gens:
        lex_le([x(*pq) for pq in order], [x(g[p], g[q]) for p, q in order])
print('c n=%d t=%d sizes=%s |D|=%d mvec=%s s1=%s sym=%d gens' % (n, t, sizes, len(Dset), a.mvec, a.s1, len(gens)), file=sys.stderr)
out = sys.stdout if a.o == '-' else open(a.o, 'w')
out.write('p cnf %d %d\n' % (pool.top, len(cl)))
for c in cl: out.write(' '.join(map(str, c)) + ' 0\n')
