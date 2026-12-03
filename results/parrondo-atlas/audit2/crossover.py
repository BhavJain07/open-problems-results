"""Independent exact crossover of g_ABABB and g_ABABABB on [0,1/10]."""
import json, sympy as sp
from model import E, drift
g5 = drift("ABABB", E); g7 = drift("ABABABB", E)
num, den = sp.fraction(sp.cancel(sp.together(g5 - g7)))
pn = sp.Poly(num, E); pd = sp.Poly(den, E)
print("deg num", pn.degree(), "deg den", pd.degree())
print("den roots in [0,1/10]:", pd.count_roots(0, sp.Rational(1, 10)))
print("num roots in [0,1/10]:", pn.count_roots(0, sp.Rational(1, 10)))
print("factorisation degrees:", [(f.degree(), m) for f, m in sp.factor_list(pn)[1]])
c = json.load(open("./projects/parrondo-atlas/research/certs/crossover.json"))
pc = sp.Poly(list(reversed([sp.Integer(x) for x in c["poly_lowest_first"]])), E)
q, rem = sp.div(pn, pc)
print("project degree-24 poly divides mine:", rem.is_zero, "quotient", q)
for f, m in sp.factor_list(pn)[1]:
    for rt in sp.Poly(f, E).real_roots():
        v = sp.N(rt, 30)
        if 0 <= v <= 0.1:
            print("root in [0,1/10] of degree-%d factor: %s" % (f.degree(), v))
            print("in (0.0936067181,0.0936067182):", sp.Rational(936067181, 10**10) < v < sp.Rational(936067182, 10**10))
# sign of g5-g7 at 0 and 1/10
print("g5-g7 at 0:", sp.N((g5 - g7).subs(E, 0)), " at 1/10:", sp.N((g5 - g7).subs(E, sp.Rational(1, 10))))
print("ABABB threshold (g5=0) roots in [0,1/10]:", [sp.N(x, 20) for x in sp.Poly(sp.fraction(sp.cancel(g5))[0], E).real_roots() if 0 <= x <= 0.1])
