#!/usr/bin/env python3
"""Erdos #580 (vertex form), reduced-host encoding.

Reduced host (edge-minimal counterexample on n = 2m vertices, see WRITEUP.md):
  L = {0..m-1}, S = {m..2m-1}; every L-vertex has degree exactly m;
  S is independent.  Edge variables:
    x(u,v)  u<v in L      (L-L edges)
    y(u,s)  u in L, s in S (L-S edges)
Base CNF = degree(u) == m for all u in L   (totalizer, full encoding)
         + lex-leader symmetry breaking for adjacent transpositions of L and
           of S (Codish et al. sb_l restricted to the subgroup Sym(L) x Sym(S)).

Usage:
  gen.py trees K            -> print all free trees on K vertices (parent arrays)
  gen.py base M OUT.cnf [--nosb]
"""
import sys, itertools

# ---------------------------------------------------------------- trees
def canon_rooted(adj, v, p):
    return '(' + ''.join(sorted(canon_rooted(adj, w, v) for w in adj[v] if w != p)) + ')'

def centers(adj):
    n = len(adj)
    if n == 1:
        return [0]
    deg = [len(a) for a in adj]
    leaves = [v for v in range(n) if deg[v] <= 1]
    rem = n
    while rem > 2:
        nl = []
        for v in leaves:
            rem -= 1
            for w in adj[v]:
                deg[w] -= 1
                if deg[w] == 1:
                    nl.append(w)
            deg[v] = 0
        leaves = nl
    return leaves

def canon_free(adj):
    return min(canon_rooted(adj, c, -1) for c in centers(adj))

def edges_to_adj(n, edges):
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b); adj[b].append(a)
    return adj

def all_trees(k):
    """All free trees on k vertices up to isomorphism, as edge lists
    (grown leaf by leaf, deduplicated by AHU centre canonical form)."""
    level = {canon_free([[]]): []}
    for n in range(2, k + 1):
        new = {}
        for edges in level.values():
            for v in range(n - 1):
                e2 = edges + [(v, n - 1)]
                c = canon_free(edges_to_adj(n, e2))
                if c not in new:
                    new[c] = e2
        level = new
    out = []
    for c in sorted(level):
        out.append(level[c])
    return out

A000055 = [1, 1, 1, 1, 2, 3, 6, 11, 23, 47, 106, 235, 551, 1301]

# ---------------------------------------------------------------- CNF
class CNF:
    def __init__(self):
        self.nv = 0
        self.cl = []
    def new(self):
        self.nv += 1
        return self.nv
    def add(self, c):
        self.cl.append(list(c))

def var_maps(m, cnf):
    X = {}
    for u in range(m):
        for v in range(u + 1, m):
            X[(u, v)] = X[(v, u)] = cnf.new()
    Y = {}
    for u in range(m):
        for s in range(m, 2 * m):
            Y[(u, s)] = cnf.new()
    return X, Y

def edge_var(m, X, Y, a, b):
    """variable of edge ab, or None if the edge is impossible (S-S)."""
    if a < m and b < m:
        return X[(a, b)]
    if a < m <= b:
        return Y[(a, b)]
    if b < m <= a:
        return Y[(b, a)]
    return None

def totalizer(cnf, xs, cap):
    """Return outputs o[1..cap] with o[k] <-> (sum xs >= k) (full encoding,
    counts truncated at cap)."""
    if len(xs) == 1:
        return [None, xs[0]]
    h = len(xs) // 2
    a = totalizer(cnf, xs[:h], cap)
    b = totalizer(cnf, xs[h:], cap)
    p, q = len(a) - 1, len(b) - 1
    r_len = min(p + q, cap)
    r = [None] + [cnf.new() for _ in range(r_len)]
    for i in range(p + 1):
        for j in range(q + 1):
            k = i + j
            # a>=i and b>=j -> r>=i+j
            if 1 <= k <= r_len:
                c = [r[k]]
                if i: c.append(-a[i])
                if j: c.append(-b[j])
                cnf.add(c)
            # a<i+1 and b<j+1 -> r<i+j+1
            k1 = i + j + 1
            if 1 <= k1 <= r_len:
                c = [-r[k1]]
                if i + 1 <= p: c.append(a[i + 1])
                if j + 1 <= q: c.append(b[j + 1])
                cnf.add(c)
    return r

def lex_leq(cnf, A, B):
    """A <=_lex B for lists of literals (0 < 1). Constants allowed as None
    meaning false."""
    pairs = [(a, b) for a, b in zip(A, B) if not (a is None and b is None)]
    e = None  # None = true
    for idx, (a, b) in enumerate(pairs):
        # e -> (a <= b)  :  -e v -a v b
        c = []
        if e is not None: c.append(-e)
        if a is not None: c.append(-a)
        if b is not None: c.append(b)
        if a is not None:  # a constant false: a <= b holds trivially
            cnf.add(c)
        if idx == len(pairs) - 1:
            break
        # e & (a == b) -> e2
        e2 = cnf.new()
        # (a==b) cases: both false or both true
        # e & -a & -b -> e2 ; e & a & b -> e2
        base = [] if e is None else [-e]
        c1 = base + [e2]
        if a is not None: c1.append(a)
        if b is not None: c1.append(b)
        cnf.add(c1)
        if a is not None and b is not None:
            cnf.add(base + [-a, -b, e2])
        e = e2

def row(m, X, Y, i):
    """row i of adjacency matrix over columns 0..2m-1 (None = const false)."""
    return [None if j == i else edge_var(m, X, Y, i, j) for j in range(2 * m)]

def base_cnf(m, sb=True, deg=None, degcon=True, sdeg=False):
    """sdeg=True adds, for every s in S, a full totalizer over its edges with
    deg(s) <= deg-1 (S-vertices are not high-degree vertices) and records
    cnf.big[s] = variable equivalent to deg(s) >= deg-1."""
    if deg is None: deg = m
    cnf = CNF()
    cnf.big = {}
    X, Y = var_maps(m, cnf)
    for u in (range(m) if degcon else []):
        xs = [edge_var(m, X, Y, u, j) for j in range(2 * m) if j != u]
        o = totalizer(cnf, xs, deg + 1)
        cnf.add([o[deg]])
        if len(o) - 1 >= deg + 1:
            cnf.add([-o[deg + 1]])
    if sdeg:
        for sv in range(m, 2 * m):
            ys = [Y[(u, sv)] for u in range(m)]
            o = totalizer(cnf, ys, deg)
            assert len(o) - 1 == deg
            cnf.add([-o[deg]])
            cnf.big[sv] = o[deg - 1]
    if sb:
        for grp in (range(m), range(m, 2 * m)):
            g = list(grp)
            for i, j in zip(g, g[1:]):
                ri, rj = row(m, X, Y, i), row(m, X, Y, j)
                keep = [c for c in range(2 * m) if c not in (i, j)]
                lex_leq(cnf, [ri[c] for c in keep], [rj[c] for c in keep])
    return cnf, X, Y

def write_cnf(cnf, path, header_comments=()):
    with open(path, 'w') as f:
        for h in header_comments:
            f.write('c %s\n' % h)
        f.write('p cnf %d %d\n' % (cnf.nv, len(cnf.cl)))
        for c in cnf.cl:
            f.write(' '.join(map(str, c)) + ' 0\n')

if __name__ == '__main__':
    if sys.argv[1] == 'trees':
        k = int(sys.argv[2])
        T = all_trees(k)
        assert len(T) == A000055[k], (len(T), A000055[k])
        for i, e in enumerate(T):
            print(i, ' '.join('%d-%d' % ab for ab in e))
    elif sys.argv[1] == 'base':
        m = int(sys.argv[2])
        sb = '--nosb' not in sys.argv
        deg = int(sys.argv[sys.argv.index('--deg') + 1]) if '--deg' in sys.argv else m
        sdeg = '--sdeg' in sys.argv
        cnf, X, Y = base_cnf(m, sb, deg, sdeg=sdeg)
        nedge = m * (m - 1) // 2 + m * m
        write_cnf(cnf, sys.argv[3], ['erdos580 base m=%d deg=%d sb=%d sdeg=%d edgevars=1..%d' % (m, deg, sb, sdeg, nedge),
                                     'x(u,v) u<v<m enumerated lexicographically, then y(u,s) u<m, m<=s<2m lexicographically']
                  + ['big %d %d' % (sv, b) for sv, b in sorted(cnf.big.items())])
        print(cnf.nv, len(cnf.cl))
