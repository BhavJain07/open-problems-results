# Shared exact helpers (pure Python, Fractions only).
from fractions import Fraction as Fr

def elems(s, m): return [i for i in range(m) if s >> i & 1]

def dominates(t, s, m):
    """True iff w(t) >= w(s) for every weight vector w_0>=w_1>=...>=w_{m-1}>=0."""
    a = elems(s, m); b = elems(t, m)
    if len(b) < len(a): return False
    return all(b[i] <= a[i] for i in range(len(a)))

def upclosure(ins, m):
    return [t for t in range(1, 1 << m) if any(dominates(t, s, m) for s in ins)]

# polynomials: list of Fractions, coef[i] of p^i
def padd(a, b):
    n = max(len(a), len(b)); return trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)])
def pmul(a, b):
    r = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b): r[i + j] += x * y
    return trim(r)
def trim(a):
    a = [Fr(x) for x in a]
    while len(a) > 1 and a[-1] == 0: a.pop()
    return a
def pev(a, x):
    r = Fr(0)
    for c in reversed(a): r = r * x + c
    return r
def pder(a): return trim([i * a[i] for i in range(1, len(a))] or [0])
def prem(a, b):
    a = trim(a); b = trim(b)
    while len(a) >= len(b) and any(a):
        f = a[-1] / b[-1]; d = len(a) - len(b)
        a = trim([a[i] - (f * b[i - d] if i >= d else 0) for i in range(len(a))])
        if len(a) == 1 and a[0] == 0: break
        if len(a) < len(b): break
    return a
def iszero(a): return all(c == 0 for c in a)
def sturm_count(a, lo, hi):
    """number of distinct real roots of a in (lo, hi] (a not identically zero)."""
    seq = [trim(a), pder(a)]
    while not iszero(seq[-1]) and len(seq[-1]) > 1:
        r = prem(seq[-2], seq[-1])
        if iszero(r): break
        seq.append([-c for c in r])
    def V(x):
        vals = [pev(q, x) for q in seq if not iszero(q)]
        vals = [v for v in vals if v != 0]
        return sum(1 for i in range(len(vals) - 1) if (vals[i] > 0) != (vals[i + 1] > 0))
    return V(lo) - V(hi)

def gap_poly(ins_closed, m):
    """mu_p(F) - p as polynomial in p, F given as list of subsets."""
    cnt = [0] * (m + 1)
    for s in ins_closed: cnt[bin(s).count('1')] += 1
    g = [Fr(0)]
    for k in range(m + 1):
        if cnt[k]:
            t = [Fr(cnt[k])]
            for _ in range(k): t = pmul(t, [Fr(0), Fr(1)])
            for _ in range(m - k): t = pmul(t, [Fr(1), Fr(-1)])
            g = padd(g, t)
    return padd(g, [Fr(0), Fr(-1)])

def nonneg_on(g, a, b):
    """exact: g >= 0 on [a,b]? (sufficient test)"""
    if iszero(g): return True
    ga, gb = pev(g, a), pev(g, b)
    if ga < 0 or gb < 0: return False
    if a == b: return True
    n = sturm_count(g, a, b)          # roots in (a,b]
    if gb == 0: n -= 1
    if n != 0: return False
    return pev(g, (a + b) / 2) >= 0   # no interior root: constant sign inside (closes g(a)=g(b)=0 case)

# constraints: each is (coef list of length m+1 over x=(w_0..w_{m-1},p), const) meaning coef.x + const >= 0
def base_constraints(m):
    C = []
    for i in range(m - 1):
        c = [0] * (m + 1); c[i] = 1; c[i + 1] = -1; C.append((c, 0))      # w_i >= w_{i+1}
    c = [0] * (m + 1); c[m - 1] = 1; C.append((c, 0))                      # w_{m-1} >= 0
    c = [0] * (m + 1); c[m] = -1; C.append((c, Fr(1, 3)))                  # p <= 1/3
    c = [0] * (m + 1); c[m] = 1; c[0] = -1; C.append((c, 0))               # p >= w_0
    for k in range(m + 1):                                                 # 0 <= x_k <= 1 (implied; explicit)
        c = [0] * (m + 1); c[k] = 1; C.append((c, 0))
        c = [0] * (m + 1); c[k] = -1; C.append((c, 1))
    return C
def set_constraint(s, m, inside):
    c = [0] * (m + 1)
    for i in elems(s, m): c[i] = 1
    c[m] = -1
    if not inside: c = [-x for x in c]
    return (c, 0)

def check_bound(C, m, y, lam, target, sense):
    """Verify: for all x with C(x)>=0 and sum w = 1 and x in [0,1]^(m+1):
       sense=+1: target.x >= bound ; returns bound (exact) using
       target = sum y_j c_j + lam*1_w + r  =>  target.x >= -sum y_j d_j + lam + sum min(r_k,0)."""
    assert all(v >= 0 for v in y)
    r = [Fr(t) for t in target]
    for (c, d), v in zip(C, y):
        if v:
            for k in range(m + 1): r[k] -= v * c[k]
    for k in range(m): r[k] -= lam
    bound = lam - sum(v * d for (c, d), v in zip(C, y) if v) + sum(min(x, 0) for x in r)
    return bound
