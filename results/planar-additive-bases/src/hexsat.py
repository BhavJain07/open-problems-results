#!/usr/bin/env python3
"""Hexagonal (triangular-lattice) additive bases.
Lattice Z[w] written in coordinates (x,y) <-> x + y*z, z = exp(i*pi/3) (60-degree basis).
Hex norm |(x,y)| = max(|x|,|y|,|x+y|).  H_m = {p : |p| <= m}, |H_m| = 3m^2+3m+1.
Sums are coordinatewise, so the additive structure is that of Z^2.

Variant R ('restricted, centred'):  A subset H_m,  A+A >= H_{2m}.
  Symmetry: the dihedral group D6 of order 12 acts linearly, fixes 0 and H_m,
  so g(A)+g(A) = g(A+A) >= H_{2m}: lex-leader for all 11 non-identity elements.
  Forced: the 6 vertices of H_m (a vertex 2u of H_{2m} = a+b with a,b in H_m
  forces a=b=u since u is an extreme point of H_m).
Variant G ('centred, unrestricted inside H_M'):  A subset H_M, A+A >= H_n (domain assumption M).
Variant A ('anchored'): hexagon with a vertex at 0 and edges along 1 and w=z^2,
  in 120-degree coordinates (u,v) <-> u + v*w:  T_n = {0<=u,v<=2n, |u-v|<=n},
  A in the cone u,v>=0  =>  A subset down-closure = [0,2n]^2 (rigorous, as KKR).
  Forced (0,0),(1,0),(0,1). Symmetry: (u,v)->(v,u)."""
import sys
from pab import encode

def hnorm(p): return max(abs(p[0]), abs(p[1]), abs(p[0] + p[1]))
def H(m): return [(x, y) for x in range(-m, m + 1) for y in range(-m, m + 1) if hnorm((x, y)) <= m]
def rot(p): x, y = p; return (-y, x + y)          # multiply by z (60 deg)
def refl(p): x, y = p; return (y, x)              # reflection swapping 1 and z
def D6():
    G = []
    for r in range(6):
        for s in range(2):
            def g(p, r=r, s=s):
                if s: p = refl(p)
                for _ in range(r): p = rot(p)
                return p
            G.append(g)
    return G
def hexvertices(m): return [(m, 0), (0, m), (-m, m), (-m, 0), (0, -m), (m, -m)]

def build_R(m, k, lex=True):
    D = H(m); T = H(2 * m)
    perms = []
    if lex:
        for g in D6()[1:]:
            perms.append({p: g(p) for p in D})
    order = sorted(D, key=lambda p: (hnorm(p), p))
    order = order[::-1]  # boundary first
    return encode(D, T, k, order=order, perms=perms, forced=hexvertices(m))

def build_G(n, M, k, lex=True):
    D = H(M); T = H(n)
    perms = [{p: g(p) for p in D} for g in D6()[1:]] if lex else []
    order = sorted(D, key=lambda p: (-hnorm(p), p))
    return encode(D, T, k, order=order, perms=perms)

def TA(n): return [(u, v) for u in range(2 * n + 1) for v in range(2 * n + 1) if abs(u - v) <= n]
def build_A(n, k, lex=True):
    D = [(u, v) for u in range(2 * n + 1) for v in range(2 * n + 1)]
    T = TA(n)
    perms = [{p: (p[1], p[0]) for p in D}] if lex else []
    forced = [(0, 0)] + ([(1, 0), (0, 1)] if n >= 1 else [])
    order = sorted(D, key=lambda p: (max(p), p))
    return encode(D, T, k, order=order, perms=perms, forced=forced)

if __name__ == "__main__":
    var = sys.argv[1]
    if var == "R":
        m, k = map(int, sys.argv[2:4]); cnf, X = build_R(m, k)
    elif var == "A":
        n, k = map(int, sys.argv[2:4]); cnf, X = build_A(n, k)
    elif var == "G":
        n, M, k = map(int, sys.argv[2:5]); cnf, X = build_G(n, M, k)
    cnf.write(sys.argv[-1], cnf.write_comments)
    print(cnf.nv, len(cnf.clauses))
