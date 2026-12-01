"""Enumerate 8-point subsets of a small integer grid with no singly-determined
direction (necessary for the base of an 8-line counterexample, cf. KN Thm 8.1 proof),
up to translation and the grid's symmetry (dihedral of square / transposition)."""
import sys, itertools
from math import gcd
def prim2(v):
    g = gcd(abs(v[0]), abs(v[1])); v = (v[0]//g, v[1]//g)
    return v if (v[0] > 0 or (v[0] == 0 and v[1] > 0)) else (-v[0], -v[1])
W, H = int(sys.argv[1]), int(sys.argv[2])
pts = [(x, y) for x in range(W) for y in range(H)]
def norm(S):
    best = None
    for f in [lambda p:(p[0],p[1]), lambda p:(-p[0],p[1]), lambda p:(p[0],-p[1]), lambda p:(-p[0],-p[1]),
              lambda p:(p[1],p[0]), lambda p:(-p[1],p[0]), lambda p:(p[1],-p[0]), lambda p:(-p[1],-p[0])]:
        T = [f(p) for p in S]; mx = min(p[0] for p in T); my = min(p[1] for p in T)
        T = tuple(sorted((p[0]-mx, p[1]-my) for p in T))
        if best is None or T < best: best = T
    return best
seen = set()
for S in itertools.combinations(pts, 8):
    if S[0][0] != 0 and True:
        pass
    xs = {p[0] for p in S}; ys = {p[1] for p in S}
    if min(xs) != 0 or min(ys) != 0: continue
    cnt = {}
    for p, q in itertools.combinations(S, 2):
        d = prim2((q[0]-p[0], q[1]-p[1])); cnt[d] = cnt.get(d, 0) + 1
    if 1 in cnt.values(): continue
    if len(cnt) == 1: continue
    k = norm(S)
    if k in seen: continue
    seen.add(k)
    print(' '.join(f"{x},{y}" for x, y in k))
