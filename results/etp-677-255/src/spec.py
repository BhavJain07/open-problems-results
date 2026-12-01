#!/usr/bin/env python3
"""Write a spec file for m677: n, automorphism group elements, per-cell domain bitmasks."""
import sys, argparse
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from fib import BASES, base_table

def cycle_perm(n, parts):
    p = list(range(n)); s = 0
    for L in parts:
        for i in range(L): p[s + i] = s + (i + 1) % L
        s += L
    assert s == n
    return p

def group_from(gens, n):
    idp = tuple(range(n)); G = {idp}; frontier = [idp]
    while frontier:
        nf = []
        for g in frontier:
            for h in gens:
                k = tuple(h[g[i]] for i in range(n))
                if k not in G: G.add(k); nf.append(k)
        frontier = nf
    return sorted(G)

def write(path, n, grp, D):
    with open(path, 'w') as f:
        f.write('%d %d\n' % (n, len(grp)))
        for g in grp: f.write(' '.join(map(str, g)) + '\n')
        for x in range(n): f.write(' '.join('%x' % D[x][y] for y in range(n)) + '\n')

def make(a):
    full = (1 << a.n) - 1 if a.base is None else None
    gens = []
    if a.base:
        Gt = base_table(a.base); p = len(Gt); k = a.k; n = p * k
        D = [[sum(1 << (Gt[x // k][y // k] * k + s) for s in range(k)) for y in range(n)] for x in range(n)]
        if a.lam is not None:
            gens.append([((a.lam * (v // k)) % p) * k + v % k for v in range(n)])
    else:
        n = a.n
        D = [[(1 << n) - 1] * n for _ in range(n)]
    if a.sigma:
        gens.append(cycle_perm(n, [int(v) for v in a.sigma.split(',')]))
    if a.fail is not None:
        for y in range(n): D[y][a.fail] &= ~(1 << a.fail)
    if a.row0:
        r = cycle_perm(n, [int(v) for v in a.row0.split(',')])
        for x in range(n): D[0][x] &= (1 << r[x])
    grp = group_from(gens, n)
    # make domains group invariant
    for g in grp:
        for x in range(n):
            for y in range(n):
                m = D[x][y]; mm = 0
                for z in range(n):
                    if (m >> z) & 1: mm |= 1 << g[z]
                D[g[x]][g[y]] &= mm
    return n, grp, D

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--n', type=int); ap.add_argument('--base'); ap.add_argument('--k', type=int)
    ap.add_argument('--lam', type=int); ap.add_argument('--sigma'); ap.add_argument('--fail', type=int); ap.add_argument('--row0')
    a = ap.parse_args()
    n, grp, D = make(a)
    write(a.out, n, grp, D)
