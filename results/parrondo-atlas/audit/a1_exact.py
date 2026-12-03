"""Independent audit: ring identity, exact drifts, thresholds (no producer code used).

Usage: uv run python a1_exact.py {ring|baseline|thresh}
Stationary laws: diagonal cofactors of (I-Q) (valid for an irreducible chain,
rank M-1), computed directly; for the ring identity we verify the tree weights
satisfy the balance equations AND that the probability current
pi_i w_i - pi_{i+1} l_{i+1} equals prod w - prod l, with w_i, l_i independent
indeterminates.  Numeric cross-check with random rationals by linear solve.
"""
import sys, random
from fractions import Fraction as Fr
import sympy as sp

e = sp.symbols('epsilon')


def ring_P(w):
    M = len(w)
    P = sp.zeros(M, M)
    for i in range(M):
        P[i, (i + 1) % M] += w[i]
        P[i, (i - 1) % M] += 1 - w[i]
    return P


def stationary(Q):
    M = Q.shape[0]
    A = sp.eye(M) - Q
    c = [A.minor_submatrix(i, i).det(method='berkowitz') for i in range(M)]
    c = [sp.expand(x) for x in c]
    s = sp.expand(sum(c))
    return [x / s for x in c]


def coins(eps, M=3):
    a = sp.Rational(1, 2) - eps
    return a, [sp.Rational(1, 10) - eps] + [sp.Rational(3, 4) - eps] * (M - 1)


def drift_word(word, eps, M=3, gamma=None):
    a, wB = coins(eps, M)
    ws = {'A': [a] * M, 'B': wB}
    if gamma is not None:
        ws['C'] = [gamma * a + (1 - gamma) * x for x in wB]
    Ps = {k: ring_P(v) for k, v in ws.items()}
    Q = sp.eye(M)
    for s in word:
        Q = Q * Ps[s]
    Q = Q.applyfunc(sp.expand)
    pi = sp.Matrix([stationary(Q)])
    tot = 0
    for s in word:
        tot += sum(pi[i] * (2 * ws[s][i] - 1) for i in range(M))
        pi = (pi * Ps[s])
    return sp.cancel(sp.together(tot / len(word)))


def tree_w(w, l):
    M = len(w)
    return [sum(sp.prod([w[(i - j) % M] for j in range(1, k + 1)]) *
                sp.prod([l[(i + j) % M] for j in range(1, M - k)]) for k in range(M))
            for i in range(M)]


def sturm_count(p, lo, hi):
    """number of distinct real roots of p in (lo, hi] via own Sturm chain"""
    x = p.gens[0]
    seq = [p, p.diff(x)]
    while not seq[-1].is_zero and seq[-1].degree() > 0:
        r = -seq[-2].rem(seq[-1])
        if r.is_zero:
            break
        seq.append(r)
    def V(t):
        vals = [q.eval(t) for q in seq]
        vals = [v for v in vals if v != 0]
        return sum(1 for u, v in zip(vals, vals[1:]) if u * v < 0)
    return V(lo) - V(hi)


def analyse(name, expr):
    num, den = sp.fraction(sp.factor(expr))
    pn = sp.Poly(sp.expand(num), e)
    pd = sp.Poly(sp.expand(den), e)
    lo, hi = sp.Rational(0), sp.Rational(1, 10)
    roots = [r for r in pn.real_roots() if lo < r < hi]
    droots = [r for r in pd.real_roots() if lo <= r <= hi]
    sq = sp.Poly(sp.quo(pn, sp.gcd(pn, pn.diff(e))), e)
    print(f"{name}: drift = {sp.factor(expr)}")
    print(f"   num roots in (0,1/10): {[sp.N(r, 12) for r in roots]}  (own Sturm count of squarefree num in (0,1/10]: {sturm_count(sq, lo, hi)});"
          f" den roots in [0,1/10]: {len(droots)}; sign @1/200: {sp.sign(expr.subs(e, sp.Rational(1, 200)))}")
    return roots


if __name__ == '__main__':
    sec = sys.argv[1]
    if sec == 'ring':
        for M in range(2, 11):
            w = list(sp.symbols(f'w0:{M}')); l = list(sp.symbols(f'l0:{M}'))
            t = tree_w(w, l)
            bal = all(sp.expand(t[j] * (w[j] + l[j]) - t[(j - 1) % M] * w[(j - 1) % M] - t[(j + 1) % M] * l[(j + 1) % M]) == 0 for j in range(M))
            # balance as stated requires w_j + l_j = 1; check modulo that ideal
            balmod = all(sp.expand((t[j] - t[(j - 1) % M] * w[(j - 1) % M] - t[(j + 1) % M] * l[(j + 1) % M]).subs({l[k]: 1 - w[k] for k in range(M)})) == 0 for j in range(M))
            cur = all(sp.expand(t[i] * w[i] - t[(i + 1) % M] * l[(i + 1) % M] - (sp.prod(w) - sp.prod(l))) == 0 for i in range(M))
            Z = sp.expand(sum(t)); terms = sp.Poly(Z, *w, *l).terms()
            pos = all(c > 0 for _, c in terms)
            # numeric cross-check: random rational coins, linear-solve stationary law
            ok = True
            for _ in range(3):
                wr = [Fr(random.randint(1, 99), 100) for _ in range(M)]
                P = ring_P([sp.Rational(x.numerator, x.denominator) for x in wr])
                A = (P.T - sp.eye(M))[:M - 1, :].col_join(sp.ones(1, M))
                pi = A.LUsolve(sp.zeros(M - 1, 1).col_join(sp.Matrix([1])))
                mu = sum(pi[i] * (2 * P[i, (i + 1) % M] - 1) for i in range(M))
                ww = [P[i, (i + 1) % M] for i in range(M)]
                mu2 = M * (sp.prod(ww) - sp.prod([1 - x for x in ww])) / sum(tree_w(ww, [1 - x for x in ww]))
                ok &= sp.simplify(mu - mu2) == 0
            print(f"M={M}: balance(indep w,l: {bal}; mod w+l=1: {balmod}) current-identity {cur}; Z monomials {len(terms)} all positive {pos}; numeric linear-solve match {ok}")
    elif sec == 'baseline':
        for eps in [sp.Rational(1, 200), sp.Integer(0)]:
            a, wB = coins(eps)
            piB = stationary(ring_P(wB))
            print('eps', eps, 'A', 2 * a - 1, 'B', drift_word('B', eps), 'piB', piB)
            wm = [(a + x) / 2 for x in wB]
            pim = stationary(ring_P(wm))
            print('  mix', drift_word('C', eps, gamma=sp.Rational(1, 2)), 'pi', pim, 'pwin', sum(pim[i] * wm[i] for i in range(3)))
            for wd in ['AB', 'AAB', 'ABB', 'AABB', 'ABABB']:
                d = drift_word(wd, eps)
                print('  ', wd, d, sp.N(d, 7))
    elif sec == 'thresh':
        analyse('A', 2 * coins(e)[0] - 1)
        analyse('B', drift_word('B', e))
        analyse('mix1/2', drift_word('C', e, gamma=sp.Rational(1, 2)))
        for wd in ['AB', 'AAB', 'ABB', 'AABB', 'ABABB']:
            analyse(wd, drift_word(wd, e))
