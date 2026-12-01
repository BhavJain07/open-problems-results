"""From a spanning line-all-even set S in Z^3, produce an explicit planar all-even set
A = pi(S) in Z^2 together with an admissible, non-affine height function z, i.e. an
explicit non-height-rigid planar all-even set (refuting 'every planar all-even set is
height-rigid', Kalmanovich-Nivasch Thm 3.3 form).  All checks are exact integer arithmetic.

pi(x,y,z) = (x + a z, y + b z), height = z.

Usage: python3 -I planar_cert.py points.txt a b out.txt
"""
import sys
from math import gcd
from itertools import combinations
from fractions import Fraction

def prim2(v):
    g = gcd(abs(v[0]), abs(v[1]))
    v = (v[0]//g, v[1]//g)
    return v if (v[0] > 0 or (v[0] == 0 and v[1] > 0)) else (-v[0], -v[1])

def main():
    fn, a, b, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    P = [tuple(map(int, l.split())) for l in open(fn) if l.strip()]
    A = [(x + a*z, y + b*z) for (x, y, z) in P]
    H = {A[i]: P[i][2] for i in range(len(P))}
    n = len(A)
    assert len(set(A)) == n, "projection not injective"
    # 1. planar all-even: for every secant direction, #lines even; |A| even
    assert n % 2 == 0
    classes = {}
    for p, q in combinations(A, 2):
        d = prim2((q[0]-p[0], q[1]-p[1]))
        classes.setdefault(d, []).append((p, q))
    odd = 0
    for d, prs in classes.items():
        nl = len({d[0]*p[1] - d[1]*p[0] for p in A})   # line invariant: det(d, p)
        if nl % 2: odd += 1
    print(f"|A|={n} secant directions={len(classes)} odd={odd}")
    assert odd == 0, "not all-even"
    # 2. admissibility of z: for every parallel class, (z(q)-z(p)) / (q-p) is a common
    #    scalar multiple: z(q)-z(p) = s_d * t where q-p = t*d.  Check that s_d is constant.
    for d, prs in classes.items():
        s = None
        for p, q in prs:
            t = (q[0]-p[0])//d[0] if d[0] else (q[1]-p[1])//d[1]
            assert (q[0]-p[0], q[1]-p[1]) == (t*d[0], t*d[1])
            val = Fraction(H[q]-H[p], t)
            if s is None: s = val
            assert s == val, ("not admissible", d, p, q)
    print("height function z is admissible (all parallel secants lift to parallel secants)")
    # 3. z not affine on A: find 4 points whose lifts are not coplanar
    L = [(p[0], p[1], H[p]) for p in A]
    p0 = L[0]
    def sub(u, v): return tuple(u[i]-v[i] for i in range(3))
    def det(u, v, w):
        return (u[0]*(v[1]*w[2]-v[2]*w[1]) - u[1]*(v[0]*w[2]-v[2]*w[0]) + u[2]*(v[0]*w[1]-v[1]*w[0]))
    found = None
    for i in range(1, n):
        for j in range(i+1, n):
            for k in range(j+1, n):
                if det(sub(L[i], p0), sub(L[j], p0), sub(L[k], p0)) != 0:
                    found = (0, i, j, k); break
            if found: break
        if found: break
    assert found
    print("z is not affine on A; witness lifted points:", [L[t] for t in found])
    with open(out, 'w') as f:
        for p in A:
            f.write(f"{p[0]} {p[1]} {H[p]}\n")
    print("wrote", out, "(columns: x y height)")

main()
