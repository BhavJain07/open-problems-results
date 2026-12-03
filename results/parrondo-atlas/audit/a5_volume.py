"""Independent audit of the volume brackets (non-rigorous but high-accuracy).

Reduction (own derivation): f_M(x,y) = x y^(M-1) - (1-x)(1-y)^(M-1) is linear in x,
so f_M(x,y) > 0  <=>  x > beta(y) := (1-y)^(M-1) / (y^(M-1) + (1-y)^(M-1)).
Paradox (fixed gamma): p1 < beta(p2) and gamma a + (1-gamma) p1 > beta(q),
q = gamma a + (1-gamma) p2.  So for fixed (a,p2) the p1-section is the interval
( max(0, (beta(q)-gamma a)/(1-gamma)),  beta(p2) ), and the volume is a 2-D integral.
Any gamma: lower end = inf over gamma in (0,1).
"""
import sys
import numpy as np
from scipy import integrate, optimize


def beta(y, M):
    u = (1 - y) ** (M - 1); v = y ** (M - 1)
    return u / (u + v)


def sect_len(a, p2, M, gam=0.5):
    lo = np.maximum(0.0, (beta(gam * a + (1 - gam) * p2, M) - gam * a) / (1 - gam))
    return np.maximum(0.0, beta(p2, M) - lo)


def vol_adaptive(M, gam=0.5):
    # inner integral over a in [0,1/2] with breakpoints found by sampling
    def inner(p2):
        f = lambda a: sect_len(a, p2, M, gam)
        A = np.linspace(0, 0.5, 2001)
        v = f(A)
        if v.max() <= 0:
            return 0.0
        # breakpoints: support boundary and the kink where lower end hits 0
        g1 = lambda a: beta(gam * a + (1 - gam) * p2, M) - gam * a - (1 - gam) * beta(p2, M)
        g2 = lambda a: beta(gam * a + (1 - gam) * p2, M) - gam * a
        pts = []
        for g in (g1, g2):
            s = g(A)
            for i in np.nonzero(np.sign(s[:-1]) * np.sign(s[1:]) < 0)[0]:
                pts.append(optimize.brentq(g, A[i], A[i + 1], xtol=1e-15))
        pts = sorted(set([0.0, 0.5] + pts))
        return sum(integrate.quad(f, x, y, epsabs=1e-15, epsrel=1e-12, limit=200)[0] for x, y in zip(pts, pts[1:]))
    # outer: locate support in p2 first
    P = np.linspace(1e-9, 1 - 1e-9, 4001)
    vals = np.array([inner(p) for p in P])
    nz = np.nonzero(vals > 0)[0]
    lo, hi = P[max(nz[0] - 1, 0)], P[min(nz[-1] + 1, len(P) - 1)]
    sub = np.linspace(lo, hi, 41)
    tot = 0.0
    for x, y in zip(sub, sub[1:]):
        tot += integrate.quad(inner, x, y, epsabs=1e-16, epsrel=1e-10, limit=200)[0]
    return tot, (lo, hi), np.trapezoid(vals, P)


def vol_any_gamma_grid(M, N):
    # midpoint grid in (a,p2); inner inf over gamma: coarse grid + bounded refinement
    gs = np.linspace(0.0025, 0.9975, 400)
    hA = 0.5 / N; hP = 1.0 / N
    A = (np.arange(N) + 0.5) * hA
    tot = 0.0
    for j in range(N):
        p2 = (j + 0.5) * hP
        b2 = beta(p2, M)
        q = gs[None, :] * A[:, None] + (1 - gs[None, :]) * p2
        h = (beta(q, M) - gs[None, :] * A[:, None]) / (1 - gs[None, :])
        k = np.argmin(h, axis=1)
        hmin = np.minimum(h[np.arange(N), k], b2)   # gamma -> 0 limit is beta(p2)
        cand = np.nonzero(hmin < b2 - 1e-15)[0]
        for i in cand:   # refine
            a = A[i]
            fn = lambda g: (beta(g * a + (1 - g) * p2, M) - g * a) / (1 - g)
            l = gs[max(k[i] - 1, 0)]; r = gs[min(k[i] + 1, len(gs) - 1)]
            res = optimize.minimize_scalar(fn, bounds=(l, r), method='bounded', options={'xatol': 1e-12})
            hmin[i] = min(hmin[i], res.fun)
        tot += np.maximum(0.0, b2 - np.maximum(0.0, hmin)).sum()
    return tot * hA * hP


if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'fixed':
        for M in [3, 4, 5, 6, 7, 8]:
            v, supp, trap = vol_adaptive(M)
            print(f"M={M}, gamma=1/2: V = {v:.10e}  (p2-support ~[{supp[0]:.4f},{supp[1]:.4f}], crude trapezoid {trap:.6e})", flush=True)
    elif what == 'any':
        for N in [int(x) for x in sys.argv[2:]]:
            print(f"M=3 any gamma, midpoint grid N={N}: V ~ {vol_any_gamma_grid(3, N):.6e}", flush=True)
