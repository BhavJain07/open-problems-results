"""Rigorous (ball-arithmetic) verification of the M-side inequality for an
independent re-certification of the product-method bound
    c_UC >= c0,   default c0 = 3828852595/10^10 = 0.3828852595
(also run with c0 = 95721/250000 = 0.382884, which has a comfortable margin).

Framework: Costa--Sadhu (arXiv:2610.02295) Section 6 (independent protocol +
Liu's Example 5 with ell0 = 1409/2000), with OUR OWN constants
    m = 1 - c0,  alpha = 1/(2m) + delta,  beta = 1 - alpha   (delta = 1e-10 by default),
chosen strictly below the product-method ceiling C* = 0.38288525996678.. so the
compact part has a strictly positive minimum and no tangency/Hessian argument is
needed.  All arithmetic is Arb ball arithmetic (python-flint): every accepted bound
is a theorem.  Environment overrides: UC_C0=p/q, UC_DELTA=p/q.

Inequality (M), for 0 < s <= sigma (x = e^-s, y = e^-sigma):
  F0(s,sigma) = alpha G(s+sigma) - (G(s)+G(sigma))/(2m) + beta sqrt(W0(s) W0(sigma)) > 0,
  G(u) = e^u H(e^-u),  W0(u) = e^{2u} H(g(e^-u)),  g(x) = x^2 (1 + tau (1-x)^2), tau = ell0^2.
This is equivalent to  2 alpha H(xy) + 2 beta sqrt(H(g(x))H(g(y))) >= (x H(y) + y H(x))/m.

Proof structure (WRITEUP.md, Section 4):
  P1  W0(v) >= (8/5) G(v)       for all v > 0   (analytic tails + interval bisection)
  P2  G(16 v) >= (178/25) G(v)  for all v > 0   (analytic tails + interval bisection)
  P3  scalar margins for Cases 1-3 (Costa--Sadhu's analytic case split, our constants)
  P4  branch-and-bound (mean-value form, forward-mode AD in Arb) over the compact
      remainder 2^-11 <= t <= 17, 0 <= xi <= 15/17  (s = t(1-xi), sigma = t(1+xi)).
Usage:  python verify_ms.py   (exit code 0 iff every check passes)
"""
import sys, time
from flint import arb, fmpq, ctx

ctx.prec = 160

# ---------------------------------------------------------------- parameters
ELL0 = fmpq(1409, 2000)
TAU = ELL0 * ELL0
import os
# the constant being certified (default 3828852595/10^10); override: UC_C0=p/q UC_DELTA=p/q
C0 = fmpq(*map(int, os.environ.get("UC_C0", "3828852595/10000000000").split("/")))
M = 1 - C0
DELTA = fmpq(*map(int, os.environ.get("UC_DELTA", "1/10000000000").split("/")))
ALPHA = 1 / (2 * M) + DELTA
BETA = 1 - ALPHA
A = lambda q: arb(q)
tau, m, alpha, beta = A(TAU), A(M), A(ALPHA), A(BETA)
LOG2 = arb(2).log()


def ball(lo, hi):
    lo = arb(lo); hi = arb(hi)
    mid = (lo + hi) / 2
    rad = ((hi - lo) / 2)
    return arb(mid.mid(), (rad.upper() + mid.rad()))



# ------------------------------------------------- forward-mode dual numbers
class D:
    """value + gradient (2 components); every entry is an arb ball."""
    __slots__ = ("v", "d")

    def __init__(self, v, d=(0, 0)):
        self.v = v if isinstance(v, arb) else arb(v)
        self.d = tuple(x if isinstance(x, arb) else arb(x) for x in d)

    def _c(o):
        return o if isinstance(o, D) else D(o)

    def __add__(a, b):
        b = D._c(b); return D(a.v + b.v, (a.d[0] + b.d[0], a.d[1] + b.d[1]))
    __radd__ = __add__

    def __neg__(a):
        return D(-a.v, (-a.d[0], -a.d[1]))

    def __sub__(a, b):
        return a + (-D._c(b))

    def __rsub__(a, b):
        return D._c(b) + (-a)

    def __mul__(a, b):
        b = D._c(b)
        return D(a.v * b.v, (a.d[0] * b.v + a.v * b.d[0], a.d[1] * b.v + a.v * b.d[1]))
    __rmul__ = __mul__

    def __truediv__(a, b):
        b = D._c(b); q = a.v / b.v
        return D(q, ((a.d[0] - q * b.d[0]) / b.v, (a.d[1] - q * b.d[1]) / b.v))

    def __rtruediv__(a, b):
        return D._c(b) / a


def exp(x):
    if isinstance(x, D):
        e = x.v.exp(); return D(e, (e * x.d[0], e * x.d[1]))
    return x.exp()


def expm1(x):
    if isinstance(x, D):
        e = x.v.exp(); return D(x.v.expm1(), (e * x.d[0], e * x.d[1]))
    return x.expm1()


def log(x):
    if isinstance(x, D):
        return D(x.v.log(), (x.d[0] / x.v, x.d[1] / x.v))
    return x.log()


def sqrt(x):
    if isinstance(x, D):
        r = x.v.sqrt(); return D(r, (x.d[0] / (2 * r), x.d[1] / (2 * r)))
    return x.sqrt()


def _phi_pt(x):
    """phi(x) = -log(1-x)/x = sum_{k>=0} x^k/(k+1)  at a point (arb), 0<=x<1."""
    if x == 0:
        return arb(1), arb(fmpq(1, 2))
    l = (-x).log1p()
    return -l / x, (x / (1 - x) + l) / (x * x)


def _hull(a, b):
    lo = a.lower(); hi = b.upper()
    lo = arb(lo); hi = arb(hi)
    return ball(lo, hi)


def phi(X):
    """Monotone enclosure: phi and phi' are increasing on [0,1) (positive series)."""
    v = X.v if isinstance(X, D) else X
    lo = v.lower(); hi = v.upper()
    lo = arb(0) if lo <= 0 else arb(lo)
    hi = arb(hi)
    if not (hi < 1):   # enclosure too wide: return NaN so that the box is split
        nan = arb("nan")
        return D(nan, (nan, nan)) if isinstance(X, D) else nan
    p0, d0 = _phi_pt(lo); p1, d1 = _phi_pt(hi)
    pv = _hull(p0, p1); dv = _hull(d0, d1)
    if isinstance(X, D):
        return D(pv, (dv * X.d[0], dv * X.d[1]))
    return pv


def G(u):
    """G(u) = e^u H(e^-u) = u + (1-x) phi(x),  x = e^-u   (exact identity)."""
    x = exp(-u)
    omx = -expm1(-u)
    return u + omx * phi(x)


def W0(u):
    """W0(u) = e^{2u} H(g(x)) = A (2u - log A) + A (1-g) phi(g),
    x = e^-u, A = 1 + tau (1-x)^2, g = x^2 A   (exact identity)."""
    x = exp(-u)
    omx = -expm1(-u)
    Aa = 1 + tau * omx * omx
    g = x * x * Aa
    # 1 - g = (1 - x^2) - tau x^2 (1-x)^2 = omx(1+x) - tau x^2 omx^2
    omg = omx * (1 + x) - tau * x * x * omx * omx
    return Aa * (2 * u - log(Aa)) + Aa * omg * phi(g)


def F0_st(s, S):
    return alpha * G(s + S) - (G(s) + G(S)) / (2 * m) + beta * sqrt(W0(s) * W0(S))


def F0_txi(t, xi):
    return F0_st(t * (1 - xi), t * (1 + xi))


FAIL = []


def check(name, cond, info=""):
    print(("PASS " if cond else "FAIL ") + name + ("  " + info if info else ""))
    if not cond:
        FAIL.append(name)


# ------------------------------------------------------------- P3 scalars
def scalars():
    print("parameters: c0 =", C0, " m =", M, "\n alpha =", ALPHA, "\n beta =", BETA)
    check("0<beta<1, alpha>1/(2m)", (0 < BETA) and (BETA < 1) and ALPHA > 1 / (2 * M))
    check("tau<1", TAU < 1)
    c1 = (8 * beta / 5) * arb(fmpq(178, 25)).sqrt() - 1 / (2 * m)
    check("Case1 margin (8b/5)sqrt(178/25)-1/(2m) > 0", c1 > 0, str(c1))
    c2 = beta * W0(arb(2)) - 1 / (2 * m)
    check("Case2 margin beta*W0(2)-1/(2m) > 0", c2 > 0, str(c2))
    c3 = 8 * beta * LOG2 - 1 / (2 * m)
    check("Case3 margin 8 beta log2 - 1/(2m) > 0", c3 > 0, str(c3))


# ------------------------------------------------------ 1-D global checks
def bb1d(f, lo, hi, name, maxn=200000):
    stack = [(arb(lo), arb(hi))]; n = 0; minlb = None
    while stack:
        a, b = stack.pop(); n += 1
        if n > maxn:
            check(name, False, "resource limit"); return
        val = f(ball(a, b))
        if val > 0:
            lb = val.lower(); minlb = lb if minlb is None or lb < minlb else minlb
            continue
        mid = arb(((a + b) / 2).mid())
        if not (mid > a and mid < b):
            check(name, False, "cannot split at %s" % a); return
        stack.append((a, mid)); stack.append((mid, b))
    check(name, True, "%d intervals, min lower bound %s" % (n, minlb.str(5, radius=False)))


def tails():
    # ---- P2 small v in (0, 1e-3]:  G(16v) >= 16v(1-log(16v)) (valid 16v<=1),
    #      G(v) <= v + v e^v(-log v + v).  With L=-log v >= log 1000, e^v<=e^{1/1000}:
    #      [16(1-log16+L) - 7.12(1+e^{.001}(L+.001))] is increasing in L.
    e1 = arb(fmpq(1, 1000)).exp(); L = arb(1000).log(); k = arb(fmpq(178, 25))
    coefL = 16 - k * e1
    val = 16 * (1 - arb(16).log() + L) - k * (1 + e1 * (L + arb(fmpq(1, 1000))))
    check("P2 small tail v<=1e-3", coefL > 0 and val > 0, str(val))
    # ---- P2 large v>=1:  G(16v) >= 16v + 1 - e^{-16v},  G(v) <= v+1
    #      16v+1-e^{-16} - 7.12(v+1) = 8.88 v - 6.12 - e^{-16} >= 8.88-6.12-e^-16 > 0
    val = 16 + 1 - arb(-16).exp() - k * 2
    check("P2 large tail v>=1", val > 0 and (16 - k) > 0, str(val))
    # ---- P1 small v in (0,1e-4]:  W0(v) >= 2v log(1/(2v)),  G(v) <= v + v e^v(L+v)
    #      need 2(L - log2) - 1.6(1 + e^v (L+v)) >= 0, increasing in L since 2 - 1.6e^v > 0
    e4 = arb(fmpq(1, 10**4)).exp(); L = arb(10**4).log(); k = arb(fmpq(8, 5))
    val = 2 * (L - LOG2) - k * (1 + e4 * (L + arb(fmpq(1, 10**4))))
    check("P1 small tail v<=1e-4", (2 - k * e4) > 0 and val > 0, str(val))
    # ---- P1 large v>=5:  W0(v) >= 2v (needs g<=1/e: (1+tau)e^{-2v} <= 1/e),  G(v)<=v+1
    val = 2 * 5 - k * 6
    check("P1 large tail v>=5", val > 0 and (1 + tau) * arb(-10).exp() < arb(-1).exp() and (2 - k) > 0, str(val))
    # middle ranges by interval bisection
    bb1d(lambda v: W0(v) - arb(fmpq(8, 5)) * G(v), fmpq(1, 10**4), 5, "P1 middle [1e-4,5]")
    bb1d(lambda v: G(16 * v) - arb(fmpq(178, 25)) * G(v), fmpq(1, 1000), 1, "P2 middle [1e-3,1]")


# ------------------------------------------------------- 2-D branch & bound
def box_lb(t0, t1, x0, x1):
    tc = arb(((t0 + t1) / 2).mid()); xc = arb(((x0 + x1) / 2).mid())
    dt = max((tc - t0).upper(), (t1 - tc).upper()); dx = max((xc - x0).upper(), (x1 - xc).upper())
    fc = F0_txi(tc, xc)
    T = ball(t0, t1); X = ball(x0, x1)
    Fd = F0_txi(D(T, (1, 0)), D(X, (0, 1)))
    lb = fc - abs(Fd.d[0]) * arb(dt) - abs(Fd.d[1]) * arb(dx)
    if lb > 0:
        return lb
    nat = Fd.v
    if nat > 0:
        return nat
    return None


def skip(t0, t1, x0, x1):
    s_lo = t0 * (1 - x1); s_hi = t1 * (1 - x0)
    S_lo = t0 * (1 + x0); S_hi = t1 * (1 + x1)
    if s_lo >= 2: return "case2"
    if S_hi <= fmpq(1, 1024): return "case3"
    if S_lo >= 16 * s_hi: return "case1"
    return None


def bb2d(maxn=3_000_000):
    t0, t1 = fmpq(1, 2048), fmpq(17)
    x0, x1 = fmpq(0), fmpq(15, 17)
    # initial grid: geometric in t
    stack = []
    edges = [t0]
    while edges[-1] < t1:
        nxt = edges[-1] * fmpq(5, 4)
        edges.append(nxt if nxt < t1 else t1)
    for a, b in zip(edges[:-1], edges[1:]):
        for j in range(8):
            stack.append((a, b, x1 * j / 8, x1 * (j + 1) / 8))
    n = 0; acc = 0; skipped = {"case1": 0, "case2": 0, "case3": 0}; minlb = None; minbox = None
    tt = time.time()
    while stack:
        a, b, c, d = stack.pop(); n += 1
        if n > maxn:
            check("P4 2-D cover", False, "resource limit"); return
        sk = skip(a, b, c, d)
        if sk:
            skipped[sk] += 1; continue
        lb = box_lb(arb(a), arb(b), arb(c), arb(d))
        if lb is not None:
            acc += 1
            if minlb is None or lb.lower() < minlb:
                minlb = lb.lower(); minbox = (a, b, c, d)
            continue
        # split the side with larger relative effect
        if (b - a) / b * 4 >= (d - c):
            mid = (a + b) / 2; stack += [(a, mid, c, d), (mid, b, c, d)]
        else:
            mid = (c + d) / 2; stack += [(a, b, c, mid), (a, b, mid, d)]
        if (b - a) < fmpq(1, 10**12) or (d - c) < fmpq(1, 10**12):
            check("P4 2-D cover", False, "box too small %s" % ((a, b, c, d),)); return
    check("P4 2-D cover", True,
          "%d boxes visited, %d accepted, skipped %s, min lower bound %s at t in [%s,%s], xi in [%s,%s]  (%.0fs)"
          % (n, acc, skipped, minlb.str(5, radius=False), float(minbox[0]), float(minbox[1]),
             float(minbox[2]), float(minbox[3]), time.time() - tt))


if __name__ == "__main__":
    scalars()
    tails()
    bb2d()
    print("\nRESULT:", "ALL CHECKS PASSED" if not FAIL else "FAILED: %s" % FAIL)
    sys.exit(0 if not FAIL else 1)
