#!/usr/bin/env python3
"""AUDIT positive control: gen46.py generalised to (n, k), k odd, case 'k-regular, every vertex in exactly
(k-1)/2 triangles'. Mirrors gen46.py line by line (same fixings, same M constraints, same lex_le, same
order scheme and same kind of group elements); for k=7, n=46 it must reproduce gen46's CNF semantics.
Usage: gen_general.py n k [--sym] [--prefix P]  -> returns (clauses, pool, info) via build()."""
import itertools
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

def build(n, k, sym=False, prefix=400, Dperms='all'):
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
        for (p, r, s, t) in ((a0, b0, c0, d0), (a0, b0, d0, c0), (a0, c0, b0, d0)):
            cl.append([-x(p, r), -x(r, s), -x(s, t), -x(t, p)])
    for i in range(n):
        lits = [x(i, j) for j in range(n) if j != i]
        cl += CardEnc.equals(lits=lits, bound=k, vpool=pool, encoding=EncType.seqcounter).clauses
    U = list(range(1, k + 1)); partner = {}
    for u in range(1, k, 2): partner[u] = u + 1; partner[u + 1] = u
    bs = k - 2; blocks = []; nxt = k + 1
    for u in range(1, k): blocks.append(list(range(nxt, nxt + bs))); nxt += bs
    blocks.append(list(range(nxt, nxt + k - 1))); nxt += k - 1
    D = list(range(nxt, n)); assert len(D) >= 0
    for j in range(1, n): fix(0, j, j in U)
    for u in U:
        for w in range(1, n):
            if w == u: continue
            if w in U: fix(u, w, partner.get(u) == w)
            else: fix(u, w, w in blocks[u - 1])
    for bi, B in enumerate(blocks):
        edges = {(B[2 * r], B[2 * r + 1]) for r in range(len(B) // 2)}
        for p, q in itertools.combinations(B, 2): fix(p, q, (p, q) in edges)
    def m(i, j):
        if i > j: i, j = j, i
        return pool.id(('m', i, j))
    for i, j in itertools.combinations(range(n), 2):
        cl.append([-m(i, j), x(i, j)])
        for z in range(n):
            if z not in (i, j): cl.append([-m(i, j), -x(i, z), -x(j, z)])
        ts = []
        for z in range(n):
            if z in (i, j): continue
            t = pool.id(('t', i, j, z)); ts.append(t)
            cl += [[-t, x(i, z)], [-t, x(j, z)]]
        cl.append([-x(i, j), m(i, j)] + ts)
    for i in range(n):
        cl += CardEnc.equals(lits=[m(i, j) for j in range(n) if j != i], bound=1, vpool=pool, encoding=EncType.seqcounter).clauses
    cl.append([m(0, k)])
    for u in range(1, k): cl.append([m(u, blocks[u - 1][-1])])
    def lex_le(X, Y):
        e = pool.id(('lx', len(cl))); cl.append([e])
        for i in range(len(X)):
            cl.append([-e, -X[i], Y[i]])
            if i + 1 < len(X):
                e2 = pool.id(('lx', len(cl), i))
                cl.append([-e, X[i], Y[i], e2]); cl.append([-e, -X[i], -Y[i], e2]); e = e2
    H = list(range(k + 1, n))
    order = [(p, q) for p in blocks[-1] for b in range(k - 1) for q in blocks[b]]
    order += [(d, q) for d in D for q in range(k + 1, n - len(D))]
    order += [(p, q) for p, q in itertools.combinations(D, 2)]
    seen = set(order)
    order += [(p, q) for p, q in itertools.combinations(H, 2) if (p, q) not in seen and (q, p) not in seen]
    order = order[:prefix]
    gens = []
    ident = lambda: list(range(n))
    npr = (k - 1) // 2
    Dp = list(itertools.permutations(range(len(D)))) if len(D) <= 3 else [tuple(range(len(D)))] + [tuple(list(range(i)) + [i + 1, i] + list(range(i + 2, len(D)))) for i in range(len(D) - 1)]
    for pp in itertools.permutations(range(npr)):
        for fl in itertools.product([0, 1], repeat=npr):
            for dp in Dp:
                g = ident()
                for r in range(npr):
                    for s in range(2):
                        src = 2 * r + s; dst = 2 * pp[r] + (s ^ fl[r])
                        g[1 + src] = 1 + dst
                        for t in range(bs): g[blocks[src][t]] = blocks[dst][t]
                for i, j in enumerate(dp): g[D[i]] = D[j]
                if g != ident(): gens.append(g)
    for bi, B in enumerate(blocks):
        npairs = len(B) // 2
        if npairs >= 1:
            g = ident(); g[B[0]], g[B[1]] = B[1], B[0]; gens.append(g)
        for r in range(npairs - 1):
            g = ident()
            g[B[2 * r]], g[B[2 * r + 2]] = B[2 * r + 2], B[2 * r]
            g[B[2 * r + 1]], g[B[2 * r + 3]] = B[2 * r + 3], B[2 * r + 1]
            gens.append(g)
    if sym:
        for g in gens:
            lex_le([x(*pr) for pr in order], [x(g[p], g[q]) for p, q in order])
    xvars = {(i, j): x(i, j) for i in range(n) for j in range(i + 1, n)}
    return cl, pool, dict(gens=gens, order=order, xvars=xvars, blocks=blocks, D=D)
