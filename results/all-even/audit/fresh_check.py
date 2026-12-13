#!/usr/bin/env python3
"""Fresh, independent checker for KN (arXiv:2610.38864) definitions.

Written for the audit (2026-12-12) without reading or importing the earlier
scripts in ../scripts.  Methods deliberately differ from those scripts:

* line counts n_S(d): union-find over all point pairs, grouped by the
  primitive (sign-normalised) direction of q-p;
* plane counts m_S(u): number of distinct integer values <u,p>;
* admissible heights of a planar set A: the space of z with, for each secant
  direction class, a common slope c_l such that z(q)-z(p) = c_l * t whenever
  q-p = t*v_l.  We eliminate c_l against one reference pair per class and
  compute the rank modulo two large primes (rank mod p <= rank over Q, so the
  nullity mod p is an upper bound for the rational nullity); together with
  explicit rational kernel vectors this pins the dimension exactly.
"""
import sys, itertools
from math import gcd
from fractions import Fraction
import numpy as np

def load(path):
    pts = []
    for line in open(path):
        s = line.replace(',', ' ').split()
        if not s or s[0].startswith('#'):
            continue
        pts.append(tuple(int(x) for x in s))
    return pts

def prim(v):
    g = 0
    for c in v:
        g = gcd(g, abs(c))
    v = tuple(c // g for c in v)
    for c in v:          # sign normalise: first nonzero coordinate positive
        if c != 0:
            if c < 0:
                v = tuple(-x for x in v)
            break
    return v, g

def line_counts(pts):
    """dict: primitive secant direction -> number of lines parallel to it meeting S."""
    n = len(pts)
    pairs = {}
    for i in range(n):
        for j in range(i + 1, n):
            d = tuple(b - a for a, b in zip(pts[i], pts[j]))
            v, _ = prim(d)
            pairs.setdefault(v, []).append((i, j))
    out = {}
    for v, plist in pairs.items():
        parent = {}
        def find(x):
            while parent.get(x, x) != x:
                parent[x] = parent.get(parent[x], parent[x])
                x = parent[x]
            return x
        merges = 0
        for i, j in plist:
            a, b = find(i), find(j)
            if a != b:
                parent[a] = b
                merges += 1
        out[v] = n - merges
    return out

def affine_rank(pts):
    p0 = pts[0]
    M = [[Fraction(c - c0) for c, c0 in zip(p, p0)] for p in pts[1:]]
    rank, cols = 0, len(p0)
    for c in range(cols):
        piv = next((r for r in range(rank, len(M)) if M[r][c] != 0), None)
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        for r in range(len(M)):
            if r != rank and M[r][c] != 0:
                f = M[r][c] / M[rank][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[rank])]
        rank += 1
    return rank

def plane_count(pts, u):
    return len({sum(a * b for a, b in zip(u, p)) for p in pts})

def is_line_all_even(pts):
    lc = line_counts(pts)
    odd = [v for v, k in lc.items() if k % 2]
    return (len(pts) % 2 == 0 and not odd), lc, odd

def is_all_even_3d(pts, lc=None):
    """Finite test: |S| even, n_S(d) even for all secant d, m_S(d1 x d2) even
    for all pairs of non-parallel secant directions.  Returns first odd witness."""
    if len(pts) % 2:
        return False, ('size', None)
    if lc is None:
        lc = line_counts(pts)
    for v, k in lc.items():
        if k % 2:
            return False, ('line', v)
    dirs = list(lc)
    seen = set()
    for a, b in itertools.combinations(dirs, 2):
        u = (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
        u, _ = prim(u)
        if u in seen:
            continue
        seen.add(u)
        if plane_count(pts, u) % 2:
            return False, ('plane', u)
    return True, None

def admissible_rows(A):
    """Rows of the admissibility system (c_l eliminated), integer entries."""
    n = len(A)
    cls = {}
    for i in range(n):
        for j in range(i + 1, n):
            d = (A[j][0] - A[i][0], A[j][1] - A[i][1])
            v, t = prim(d)
            if d != tuple(t * c for c in v):
                t = -t
            cls.setdefault(v, []).append((i, j, t))
    rows = []
    for v, plist in cls.items():
        i0, j0, t0 = plist[0]
        for (i, j, t) in plist[1:]:
            r = {}
            # t0*(z_j - z_i) - t*(z_j0 - z_i0) = 0
            for k, c in ((j, t0), (i, -t0), (j0, -t), (i0, t)):
                r[k] = r.get(k, 0) + c
            rows.append(r)
    return rows, cls

def rank_mod_p(rows, n, p):
    M = np.zeros((len(rows), n), dtype=np.int64)
    for a, r in enumerate(rows):
        for k, c in r.items():
            M[a, k] = c % p
    rank = 0
    R = M
    for c in range(n):
        nz = np.nonzero(R[rank:, c])[0]
        if len(nz) == 0:
            continue
        piv = rank + nz[0]
        R[[rank, piv]] = R[[piv, rank]]
        inv = pow(int(R[rank, c]), p - 2, p)
        R[rank] = (R[rank] * inv) % p
        col = R[:, c].copy()
        col[rank] = 0
        nzr = np.nonzero(col)[0]
        if len(nzr):
            R[nzr] = (R[nzr] - (col[nzr, None] * R[rank][None, :]) % p) % p
        rank += 1
        if rank == len(rows):
            break
    return rank

def check_height_vector(rows, z):
    return all(sum(c * z[k] for k, c in r.items()) == 0 for r in rows)

def planar_all_even(A):
    lc = line_counts([(a[0], a[1]) for a in A])
    return len(A) % 2 == 0 and all(k % 2 == 0 for k in lc.values()), lc
