"""Independent checker: line-all-even property of an integer point set in Z^3.
Usage: python3 -I check_lae.py points.txt
"""
import sys
from math import gcd
from itertools import combinations, permutations, product

def prim(v):
    g = 0
    for c in v: g = gcd(g, abs(c))
    v = tuple(c // g for c in v)
    for c in v:
        if c != 0:
            return v if c > 0 else tuple(-x for x in v)
    raise ValueError

def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

def det3(a, b, c):
    return a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0])

def load(fn):
    P = [tuple(map(int, l.split())) for l in open(fn) if l.strip()]
    assert len(set(P)) == len(P)
    return P

def line_counts(P):
    dirs = {prim(tuple(q[i]-p[i] for i in range(3))) for p, q in combinations(P, 2)}
    # line count via canonical rep: lines parallel to d through p are identified by d x p
    return {d: len({cross(d, p) for p in P}) for d in dirs}

def spans(P):
    p0 = P[0]
    V = [tuple(p[i]-p0[i] for i in range(3)) for p in P[1:]]
    # rank of V
    for a, b in combinations(V, 2):
        c = cross(a, b)
        if c != (0, 0, 0):
            for w in V:
                if sum(c[i]*w[i] for i in range(3)) != 0:
                    return True
    return False

if __name__ == "__main__":
    P = load(sys.argv[1])
    n = len(P)
    lc = line_counts(P)
    odd = [d for d, c in lc.items() if c % 2]
    print("n =", n, " secant directions =", len(lc), " odd line directions =", len(odd))
    print("min/max line count:", min(lc.values()), max(lc.values()))
    print("affinely spans R^3:", spans(P))
    print("centrally symmetric about centroid:",
          set(tuple(2*sum(p[i] for p in P) - n*p[i] for i in range(3)) for p in P) ==
          set(tuple(n*p[i] for i in range(3)) for p in P) )
