"""Independent exact checks of the finite ingredients of the K-side lemma
(Costa--Sadhu, Lemma 6.1 at ell0 = 1409/2000 and Lemma 4.3 at ell = 1):
  * Prop A.4: Bernstein coefficients of
        W (1+tau(1-2x)(1-y)) (1+tau(1-x)(1-2y)) - tau (1 - r)   on [0,45/64]^2  are > 0
  * g_ell0(45/64) > 1/2
  * identity (38):  W (1+tau(1-2x)(1-2y)) - (1+tau(1-2x)(1-y))(1+tau(1-x)(1-2y)) = tau x y
  * Prop A.2: Bernstein coefficients of W U V - (1 - r) (ell=1) on [0,43/64]^2 are > 0
All arithmetic is exact (sympy rationals).  Exit code 0 iff all pass.
"""
import sys
import sympy as sp
x, y, s, t = sp.symbols('x y s t')
FAIL = []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name + ("  " + str(info) if info != "" else "")); 
    if not ok: FAIL.append(name)

def bernstein_coeffs(P, deg=(3, 3)):
    """coefficients b_ij with P(s,t) = sum b_ij B_i^n(s) B_j^k(t) on [0,1]^2."""
    n, k = deg
    poly = sp.Poly(sp.expand(P), s, t)
    a = {(i, j): poly.coeff_monomial(s**i * t**j) for i in range(n + 1) for j in range(k + 1)}
    assert sp.Poly(sp.expand(P), s, t).total_degree() <= n + k
    for (ii, jj) in poly.monoms():
        assert ii <= n and jj <= k, "degree too high"
    b = {}
    for I in range(n + 1):
        for J in range(k + 1):
            b[(I, J)] = sum(sp.binomial(I, i) * sp.binomial(J, j) / (sp.binomial(n, i) * sp.binomial(k, j)) * a[(i, j)]
                            for i in range(I + 1) for j in range(J + 1))
    # verify the representation exactly
    B = lambda N, i, z: sp.binomial(N, i) * z**i * (1 - z)**(N - i)
    rec = sum(b[(I, J)] * B(n, I, s) * B(k, J, t) for I in range(n + 1) for J in range(k + 1))
    assert sp.expand(rec - P) == 0
    return b

tau = sp.Rational(1409, 2000)**2
W = 1 + tau * (1 - x) * (1 - y)
r = x * y * W
P4 = W * (1 + tau * (1 - 2*x) * (1 - y)) * (1 + tau * (1 - x) * (1 - 2*y)) - tau * (1 - r)
c = sp.Rational(45, 64)
b = bernstein_coeffs(P4.subs({x: c*s, y: c*t}))
mn = min(b.values())
check("Prop A.4 Bernstein coefficients all > 0", mn > 0, "min = %s = %.16f" % (mn, float(mn)))
check("Prop A.4 min equals published value 4652778828628843621308587/8388608000000000000000000",
      mn == sp.Rational(4652778828628843621308587, 8388608000000000000000000))
g = lambda z: z**2 * (1 + tau * (1 - z)**2)
check("g_ell0(45/64) > 1/2", g(c) - sp.Rational(1, 2) > 0, g(c) - sp.Rational(1, 2))
rx = sp.diff(r, x); ry = sp.diff(r, y); rxy = sp.diff(r, x, y)
check("r_x formula", sp.expand(rx - y * (1 + tau * (1 - 2*x) * (1 - y))) == 0)
check("r_y formula", sp.expand(ry - x * (1 + tau * (1 - x) * (1 - 2*y))) == 0)
check("r_xy formula", sp.expand(rxy - (1 + tau * (1 - 2*x) * (1 - 2*y))) == 0)
check("identity (38)", sp.expand(W * rxy - rx * ry / (x * y) - tau * x * y) == 0)
# ell = 1 (Lemma 4.3 / Prop A.2)
W1 = 2 - x - y + x*y; U1 = 2 - 2*x - y + 2*x*y; V1 = 2 - x - 2*y + 2*x*y; r1 = x*y*W1
c1 = sp.Rational(43, 64)
b1 = bernstein_coeffs((W1*U1*V1 - (1 - r1)).subs({x: c1*s, y: c1*t}))
check("Prop A.2 Bernstein coefficients all > 0", min(b1.values()) > 0, "min = %s" % min(b1.values()))
check("Prop A.2 corner coefficient 7", b1[(0, 0)] == 7)
check("Lemma 4.2 identity W r_xy = U V + x y",
      sp.expand(W1 * sp.diff(r1, x, y) - (U1 * V1 + x*y)) == 0)
g1 = lambda z: z**2 * (1 + (1 - z)**2)
check("g_1(43/64) > 1/2", g1(c1) - sp.Rational(1, 2) > 0, g1(c1) - sp.Rational(1, 2))
print("\nRESULT:", "ALL CHECKS PASSED" if not FAIL else "FAILED %s" % FAIL)
if __name__ == "__main__":
    sys.exit(1 if FAIL else 0)
elif FAIL:
    raise RuntimeError("exact checks failed")
