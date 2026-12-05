#!/usr/bin/env python3
"""Polarity graphs of PG(2,q) for q in {7,8,9,11} (orthogonal; unitary for q=9).
Library: polarity_graph(q, kind) -> (N, adj list of sets, absolute-point set).
Loops at absolute points are dropped, so absolute points have degree q, others q+1.
"""
import itertools


def field(q):
    """Return (elements, add, mul) tables for GF(q), q in {p, 8, 9}."""
    if q in (2, 3, 5, 7, 11, 13):
        E = list(range(q))
        add = [[(a + b) % q for b in E] for a in E]
        mul = [[(a * b) % q for b in E] for a in E]
        return E, add, mul
    if q == 8:  # bit polynomials mod x^3+x+1
        E = list(range(8))
        add = [[a ^ b for b in E] for a in E]
        def m(a, b):
            r = 0
            for i in range(3):
                if b >> i & 1: r ^= a << i
            for i in (4, 3):
                if r >> i & 1: r ^= 0b1011 << (i - 3)
            return r
        mul = [[m(a, b) for b in E] for a in E]
        return E, add, mul
    if q == 9:  # a + b i, i^2 = -1 over GF(3); element index = a + 3b
        E = list(range(9))
        def dec(x): return x % 3, x // 3
        def enc(a, b): return a % 3 + 3 * (b % 3)
        add = [[enc(dec(x)[0] + dec(y)[0], dec(x)[1] + dec(y)[1]) for y in E] for x in E]
        def m(x, y):
            a, b = dec(x); c, d = dec(y)
            return enc(a * c - b * d, a * d + b * c)
        mul = [[m(x, y) for y in E] for x in E]
        return E, add, mul
    raise ValueError(q)


def polarity_graph(q, kind='orth'):
    E, add, mul = field(q)
    inv = {a: next(b for b in E if mul[a][b] == 1) for a in E if a}
    frob = (lambda a: mul[mul[a][a]][a]) if (kind == 'unitary') else (lambda a: a)
    assert kind == 'orth' or q == 9
    pts = []
    seen = set()
    for v in itertools.product(E, repeat=3):
        if v == (0, 0, 0): continue
        f = next(c for c in v if c)
        w = tuple(mul[c][inv[f]] for c in v)
        if w not in seen: seen.add(w); pts.append(w)
    N = len(pts); assert N == q * q + q + 1
    def form(x, y):
        s = 0
        for a, b in zip(x, y): s = add[s][mul[a][frob(b)]]
        return s
    adj = [set() for _ in range(N)]
    absolute = set()
    for i in range(N):
        if form(pts[i], pts[i]) == 0: absolute.add(i)
        for j in range(i + 1, N):
            if form(pts[i], pts[j]) == 0: adj[i].add(j); adj[j].add(i)
    for a_, b_ in itertools.combinations(range(N), 2):
        assert len(adj[a_] & adj[b_]) <= 1
    return N, adj, absolute


if __name__ == '__main__':
    for q, k in ((7, 'orth'), (8, 'orth'), (9, 'orth'), (9, 'unitary'), (11, 'orth')):
        N, adj, ab = polarity_graph(q, k)
        degs = sorted({len(a) for a in adj})
        print(q, k, N, 'absolute', len(ab), 'degrees', degs, 'edges', sum(map(len, adj)) // 2)
