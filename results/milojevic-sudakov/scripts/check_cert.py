# Independent checker for certs/m*.json (does not import common.py / gen_cert.py).
# Theorem checked: for every w_0>=...>=w_{m-1}>=0 with sum 1 and every p with w_0 < p <= 1/3,
#   sum_{S: w(S) >= p} p^|S| (1-p)^(m-|S|) >= p.
# Region semantics: node region = base constraints + path constraints (in: w(S)>=p, out: w(S)<=p).
# Leaves: inf  (Farkas: region empty)
#         third (region forces p >= 1/3, so p = 1/3, covered by the Alon-Emek-Feldman-Tennenholtz p=1/n theorem)
#         poly (p in [lo,hi] on region, and mu_p(upclosure(in-sets)) - p >= 0 on [lo,hi], exact Sturm via sympy)
import sys, json
from fractions import Fraction as F
import sympy as sp

def prefix_counts(s, m):
    c = []; k = 0
    for i in range(m):
        k += (s >> i) & 1; c.append(k)
    return c
def dom(t, s, m):   # w(t) >= w(s) for all nonincreasing nonneg w  <=>  prefix counts of t dominate those of s
    a, b = prefix_counts(t, m), prefix_counts(s, m)
    return all(x >= y for x, y in zip(a, b))

def base(m):
    C = []
    for i in range(m - 1):
        c = [0] * (m + 1); c[i] = 1; c[i + 1] = -1; C.append((c, F(0)))
    c = [0] * (m + 1); c[m - 1] = 1; C.append((c, F(0)))
    c = [0] * (m + 1); c[m] = -1; C.append((c, F(1, 3)))
    c = [0] * (m + 1); c[m] = 1; c[0] = -1; C.append((c, F(0)))
    for k in range(m + 1):
        c = [0] * (m + 1); c[k] = 1; C.append((c, F(0)))
        c = [0] * (m + 1); c[k] = -1; C.append((c, F(1)))
    return C
def setc(s, m, inside):
    c = [1 if (s >> i) & 1 else 0 for i in range(m)] + [-1]
    return (c if inside else [-x for x in c], F(0))

def lower_bound(C, m, cert, target):
    # valid: x in [0,1]^(m+1) (box constraints are in C), sum_{i<m} x_i = 1
    y = {int(j): F(v) for j, v in cert["y"].items()}; lam = F(cert["lam"])
    assert all(v >= 0 for v in y.values()) and all(0 <= j < len(C) for j in y)
    r = [F(t) for t in target]
    for j, v in y.items():
        for k in range(m + 1): r[k] -= v * C[j][0][k]
    for k in range(m): r[k] -= lam
    return lam - sum(v * C[j][1] for j, v in y.items()) + sum(min(x, 0) for x in r)

P = sp.Symbol('p')
def poly_ok(cnt, m, lo, hi):
    g = sp.expand(sum(c * P**k * (1 - P)**(m - k) for k, c in enumerate(cnt)) - P)
    lo, hi = sp.Rational(lo.numerator, lo.denominator), sp.Rational(hi.numerator, hi.denominator)
    if g == 0: return True
    if g.subs(P, lo) < 0 or g.subs(P, hi) < 0: return False
    if lo == hi: return True
    poly = sp.Poly(g, P)
    sq = sp.Poly(sp.quo(poly, sp.gcd(poly, poly.diff(P))), P)
    # roots strictly inside (lo,hi): count in [lo,hi] minus endpoint roots
    n = sq.count_roots(lo, hi) - (1 if g.subs(P, lo) == 0 else 0) - (1 if g.subs(P, hi) == 0 else 0)
    if n != 0: return False
    # no interior root: sign is constant inside, so a midpoint test closes the zero-at-both-endpoints case (audit fix)
    return g.subs(P, (lo + hi) / 2) >= 0

def main(fn):
    D = json.load(open(fn)); m = D["m"]; nodes = D["nodes"]; pos = [0]
    stats = {}
    def rec(C, ins):
        nd = nodes[pos[0]]; pos[0] += 1; t = nd["t"]; stats[t] = stats.get(t, 0) + 1
        if t == "branch":
            s = nd["s"]; assert 1 <= s < (1 << m)
            rec(C + [setc(s, m, True)], ins + [s])
            rec(C + [setc(s, m, False)], ins)
        elif t == "inf":
            assert lower_bound(C, m, nd, [0] * (m + 1)) > 0      # 0 >= positive: contradiction
        elif t == "third":
            tp = [0] * (m + 1); tp[m] = 1
            assert lower_bound(C, m, nd, tp) >= F(1, 3)
        elif t == "poly":
            tp = [0] * (m + 1); tp[m] = 1
            lo = lower_bound(C, m, nd["lo"], tp); hi = -lower_bound(C, m, nd["hi"], [-x for x in tp])
            lo = max(lo, F(0)); hi = min(hi, F(1, 3))
            if lo <= hi:
                I = [u for u in range(1, 1 << m) if any(dom(u, s, m) for s in ins)]
                cnt = [0] * (m + 1)
                for u in I: cnt[bin(u).count('1')] += 1
                assert poly_ok(cnt, m, lo, hi), (ins, lo, hi)
        else: raise AssertionError(t)
    rec(base(m), [])
    assert pos[0] == len(nodes)
    print(fn, "m =", m, "OK", stats)
for fn in sys.argv[1:]: main(fn)
