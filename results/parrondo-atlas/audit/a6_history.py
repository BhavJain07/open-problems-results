"""Independent check of the PHA 2000 history-dependent game drifts (eps = 3/1000)."""
import sympy as sp
def drift(c):  # c = coins for states LL, LW, WL, WW (state = (previous, last))
    S = ['LL', 'LW', 'WL', 'WW']; P = sp.zeros(4, 4)
    for i, s in enumerate(S):
        P[i, S.index(s[1] + 'W')] += c[i]; P[i, S.index(s[1] + 'L')] += 1 - c[i]
    A = (P.T - sp.eye(4))[:3, :].col_join(sp.ones(1, 4))
    pi = A.LUsolve(sp.Matrix([0, 0, 0, 1]))
    return sp.nsimplify(sum(pi[i] * (2 * c[i] - 1) for i in range(4)))
eps = sp.Rational(3, 1000)
b = [sp.Rational(9, 10) - eps, sp.Rational(1, 4) - eps, sp.Rational(1, 4) - eps, sp.Rational(7, 10) - eps]
a = sp.Rational(1, 2) - eps
print("B' drift:", drift(b), " mix 1/2:", drift([(a + x) / 2 for x in b]), " B' at eps=0:", drift([x + eps for x in b]))
