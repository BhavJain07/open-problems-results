"""Independent checker for (weak) all-evenness of an integer point set S in Z^3:
every nonzero linear functional takes an even number of distinct values on S.
Reduction: it suffices to check |S| even, the line counts n_S(d) for all secant
directions d (= m_S(u) for generic u _|_ d), and m_S(u) for all u = d1 x d2.
Usage: python3 -I check_ae.py points.txt [--full]
Without --full, stops at the first odd direction found.
"""
import sys
from math import gcd
from itertools import combinations

def prim(v):
    g = 0
    for c in v: g = gcd(g, abs(c))
    v = tuple(c // g for c in v)
    for c in v:
        if c:
            return v if c > 0 else tuple(-x for x in v)

def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

P = [tuple(map(int, l.replace(',', ' ').split()[:3])) for l in open(sys.argv[1]) if l.strip()]
full = '--full' in sys.argv
n = len(P)
print("n =", n)
if n % 2:
    print("ODD size"); sys.exit(1)
D = sorted({prim(tuple(q[i]-p[i] for i in range(3))) for p, q in combinations(P, 2)})
bad = 0
for d in D:
    if len({cross(d, p) for p in P}) % 2:
        print("odd line direction", d); bad += 1
        if not full: sys.exit(1)
seen = set()
for i in range(len(D)):
    for j in range(i+1, len(D)):
        u = prim(cross(D[i], D[j]))
        if u in seen: continue
        seen.add(u)
        m = len({u[0]*p[0]+u[1]*p[1]+u[2]*p[2] for p in P})
        if m % 2:
            print("odd plane direction u =", u, "planes =", m); bad += 1
            if not full: sys.exit(1)
print("checked", len(D), "line directions and", len(seen), "plane normals; odd:", bad)
print("ALL-EVEN" if bad == 0 else "NOT all-even")
