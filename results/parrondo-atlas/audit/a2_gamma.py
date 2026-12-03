"""Independent audit: optimal gamma closed forms and best-mixture threshold."""
import sympy as sp
from a1_exact import drift_word, sturm_count, e

g = sp.symbols('gamma')

# --- optimal gamma for drift
for eps in [sp.Integer(0), sp.Rational(1, 200)]:
    D = sp.factor(drift_word('C', eps, gamma=g))
    num, den = sp.fraction(sp.cancel(sp.diff(D, g)))
    pn = sp.Poly(num, g)
    print(f"eps={eps}: D(gamma)={D}")
    print("   D' numerator factored:", sp.factor(num))
    rts = [r for r in pn.real_roots() if 0 < r < 1]
    print("   roots of D' num in (0,1):", [sp.N(r, 15) for r in rts], " own Sturm:", sturm_count(sp.Poly(sp.quo(pn, sp.gcd(pn, pn.diff(g))), g), 0, 1))
    dvals = [sp.N(D.subs(g, x), 12) for x in [0, sp.Rational(1, 2), 1]]
    gs = rts[0]
    print("   D(0),D(1/2),D(1) =", dvals, " D(g*) =", sp.N(D.subs(g, gs), 15), " den sign on [0,1]:", [sp.sign(sp.Poly(den, g).eval(x)) for x in (0, sp.Rational(1, 2), 1)], "den roots in [0,1]:", len([r for r in sp.Poly(den, g).real_roots() if 0 <= r <= 1]))
    if eps == 0:
        cf = 1 - sp.sqrt(11638 - 286 * sp.sqrt(1609)) / 22
        quart = 11 * g**4 - 44 * g**3 - 463 * g**2 + 1014 * g - 338
        print("   closed form:", sp.N(cf, 20), " quartic(cf) simplifies to:", sp.simplify(sp.expand(quart.subs(g, cf))), " root:", sp.N(gs, 20))
        print("   all 4 roots of quartic:", [sp.N(r, 10) for r in sp.Poly(quart, g).all_roots()])
        print("   max drift exact radical (simplified numeric):", sp.N(D.subs(g, cf), 20))

# --- best mixture threshold
F = None
eps = e
a = sp.Rational(1, 2) - eps; p1 = sp.Rational(1, 10) - eps; p2 = sp.Rational(3, 4) - eps
q0 = g * a + (1 - g) * p1; q = g * a + (1 - g) * p2
F = sp.expand(q0 * q**2 - (1 - q0) * (1 - q)**2)
print("\nF(eps,gamma) =", F)
R = sp.factor(sp.resultant(F, sp.diff(F, g), g))
print("resultant_gamma(F, F_gamma) =", R)
for fac, mult in sp.factor_list(R)[1]:
    rr = [r for r in sp.Poly(fac, e).real_roots() if 0 < r < sp.Rational(1, 10)]
    print("  factor", fac, "roots in (0,1/10):", [sp.N(r, 15) for r in rr])
cf = sp.sqrt((37 * sp.sqrt(185) - 503) / 1352)
print("closed form", sp.N(cf, 20), " biquadratic(cf) ->", sp.simplify(114244 * cf**4 + 85007 * cf**2 - 16))
# gamma at the double root and verification that max_gamma F changes sign there
es = sp.N(cf, 40)
Fe = sp.Poly(F.subs(e, es), g)
crit = [r for r in sp.Poly(sp.diff(F, g).subs(e, es), g).nroots(n=30) if r.is_real and 0 < r < 1]
print("critical gamma(s) at threshold:", crit, " F there:", [Fe.eval(c) for c in crit])
for de in [sp.Rational(-1, 10**6), sp.Rational(1, 10**6)]:
    ee = sp.Rational(sp.nsimplify(es, rational=True)) + de
    Fp = sp.Poly(F.subs(e, ee), g)
    dF = sp.Poly(sp.diff(F, g).subs(e, ee), g)
    cr = [r for r in dF.real_roots() if 0 < r < 1]
    mx = max([Fp.eval(0), Fp.eval(1)] + [sp.N(Fp.eval(sp.N(r, 50)), 20) for r in cr])
    print(f"  eps = thr{'+' if de > 0 else '-'}1e-6: max_gamma F = {sp.N(mx, 6)}")
