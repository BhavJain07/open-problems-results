"""Dimension of the space of parallelism-preserving height functions on an integer
point set S in Z^d (d=2 or 3): w : S -> R with w(q)-w(p) = t (w(s)-w(r)) whenever
q-p = t (s-r).  For d=2 this is ker R(A) of Kalmanovich-Nivasch (height-rigid iff 3).
For d=3 it is >= 4.  Computed as nullity of a matrix mod a large prime (nullity mod p
>= nullity over Q; we report both the mod-p value and note it is an upper bound on
the rank, i.e. dim_Q ker <= dim_p ker).  Optional: print a kernel basis mod p.

Usage: python liftdim.py points.txt [p]
"""
import sys
import numpy as np
from math import gcd
from itertools import combinations

def prim(v):
    g = 0
    for c in v: g = gcd(g, abs(c))
    v = tuple(c // g for c in v)
    for c in v:
        if c != 0:
            return (v if c > 0 else tuple(-x for x in v)), (g if c > 0 else -g)
    raise ValueError

def rows_for(P):
    n = len(P)
    idx = {p: i for i, p in enumerate(P)}
    classes = {}
    for i, j in combinations(range(n), 2):
        d, t = prim(tuple(P[j][k]-P[i][k] for k in range(len(P[0]))))
        classes.setdefault(d, []).append((i, j, t))
    rows = []
    for d, lst in classes.items():
        i0, j0, t0 = lst[0]
        for (i, j, t) in lst[1:]:
            # P_j - P_i = t d, P_j0 - P_i0 = t0 d  =>  t0 (w_j - w_i) - t (w_j0 - w_i0) = 0
            rows.append((i, j, i0, j0, t0, t))
    return rows

def nullity_modp(P, p=2147483629):
    n = len(P)
    rows = rows_for(P)
    M = np.zeros((len(rows), n), dtype=np.int64)
    for r, (i, j, i0, j0, t0, t) in enumerate(rows):
        M[r, j] += t0; M[r, i] -= t0; M[r, j0] -= t; M[r, i0] += t
    M %= p
    rank = 0
    R = M
    pivcols = []
    for c in range(n):
        nz = np.nonzero(R[rank:, c])[0]
        if len(nz) == 0: continue
        r = rank + nz[0]
        if r != rank:
            R[[rank, r]] = R[[r, rank]]
        inv = pow(int(R[rank, c]), p-2, p)
        R[rank] = (R[rank] * inv) % p
        others = np.nonzero(R[:, c])[0]
        others = others[others != rank]
        if len(others):
            f = R[others, c].reshape(-1, 1)
            # (R[others] - f * R[rank]) mod p, avoid overflow: f < p < 2^31, R < 2^31
            R[others] = (R[others] - (f * R[rank]) % p) % p
        pivcols.append(c)
        rank += 1
        if rank == R.shape[0]: break
        # drop zero rows occasionally to save time
        if rank % 64 == 0:
            keep = np.any(R[rank:] != 0, axis=1)
            R = np.vstack([R[:rank], R[rank:][keep]])
    return n - rank, len(rows)

if __name__ == '__main__':
    P = [tuple(map(int, l.split()[:3])) for l in open(sys.argv[1]) if l.strip()]
    if len(sys.argv) > 2 and sys.argv[2] == '2d':
        P = [p[:2] for p in P]
    k, m = nullity_modp(P)
    print(f"n={len(P)} rows={m} nullity(mod p)={k}")
