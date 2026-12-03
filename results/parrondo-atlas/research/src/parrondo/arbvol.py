"""Rigorous volume of the paradox region (50/50 random mixture) by Arb ball quadrature.

    V_M = vol{ (a, p1, p2) in [0,1/2] x [0,1]^2 : f_M(p1,p2) < 0 < f_M((a+p1)/2, (a+p2)/2) }

with f_M(x,y) = x y^n - (1-x)(1-y)^n, n = M-1.  Write beta(s) = (1-s)^n / (s^n + (1-s)^n), so
f_M(x,y) < 0 iff x < beta(y).  For fixed (a, y=p2) the admissible p1 form the interval
(max(0, u(a)), beta(y)) with u(a) = 2 beta((a+y)/2) - a, and u is strictly decreasing in a.
Let a1(y), a0(y) solve u = beta(y) and u = 0, clipped to [0, 1/2] (A1 <= A0).  Then

    I(y) = int_0^{1/2} len da = beta(y)(1/2 - A1) - 4[B((A0+y)/2) - B((A1+y)/2)] + (A0^2 - A1^2)/2,

with B an antiderivative of beta (partial fractions: beta = Q + sum_k c_k/(s - s_k), where the
poles s_k = 1/2 + (i/2) tan(pi (2k+1)/(2n)) all have Re = 1/2, |Im| >= tan(pi/(2n))/2).

V_M = int_0^1 I(y) dy.  The clip pattern of (A1, A0) changes only at roots of the four functions
u(0) - beta(y), u(0), u(1/2) - beta(y), u(1/2) (as functions of y); these are isolated
rigorously, and on each piece I(y) is analytic (the implicit roots are enclosed by a
parametric interval Newton step, valid for complex balls y), so acb.integral applies.  The
tiny intervals around each pattern change are bounded crudely by 0 <= I <= 1/2.
"""
from __future__ import annotations

import json
import time
from fractions import Fraction as Fr
from pathlib import Path

from flint import acb, arb, ctx, fmpq, fmpq_poly

ROOT = Path(__file__).resolve().parents[2]
CERTS = ROOT / "certs"
NAN = acb("nan")


class Model:
    def __init__(self, M: int):
        self.M = M
        n = self.n = M - 1
        s = fmpq_poly([0, 1])
        N = (1 - s) ** n
        D = s ** n + (1 - s) ** n
        Q, R = divmod(N, D)
        self.N, self.D, self.Q, self.R = N, D, Q, R
        self.Qint = Q.integral()
        Dd = D.derivative()
        self.poles = []
        roots = D.complex_roots()
        for r, mult in roots:
            assert mult == 1
            self.poles.append((r, self.acb_poly_eval(R, r) / self.acb_poly_eval(Dd, r)))  # residues
        self.strip = min(abs(float(r.imag.mid())) for r, _ in self.poles) * 0.9
        self.Nd = N.derivative()
        self.Dd = Dd
        # beta^(k) = Pk / D^(k+1):  P_{k+1} = P_k' D - (k+1) P_k D'
        self.Pk = [N]
        for k in range(2):
            Pk = self.Pk[-1]
            self.Pk.append(Pk.derivative() * D - (k + 1) * Pk * Dd)

    _cache: dict = {}

    @classmethod
    def acb_poly_eval(cls, p, x):
        key = (str(p), ctx.prec)
        cs = cls._cache.get(key)
        if cs is None:
            cs = [acb(arb(c)) for c in reversed(p.coeffs())]
            cls._cache[key] = cs
        r = acb(0)
        for c in cs:
            r = r * x + c
        return r

    def ok(self, s):
        """s (acb) stays inside the strip |Im s| < strip, where beta and B are analytic."""
        im = s.imag
        return float(abs(im).upper()) < self.strip if s.is_finite() else False

    def beta(self, s):
        # factored form (tight ball enclosures): (1-s)^n / (s^n + (1-s)^n)
        n = self.n
        w = (1 - s) ** n
        return w / (s ** n + w)

    def dbeta(self, s):
        # beta' = -n s^(n-1) (1-s)^(n-1) / (s^n + (1-s)^n)^2
        n = self.n
        u, v = s ** (n - 1), (1 - s) ** (n - 1)
        D = s * u + (1 - s) * v
        return -n * u * v / (D * D)

    def B(self, s):
        out = self.acb_poly_eval(self.Qint, s)
        for r, c in self.poles:
            out += c * (s - r).log()
        return out

    # ---- implicit roots: u(a; y) = T(y), u = 2 beta((a+y)/2) - a ------------------------
    def root(self, y, kind):
        """Enclosure of a with 2 beta((a+y)/2) - a = T, T = beta(y) (kind 1) or 0 (kind 0),
        valid simultaneously for every y in the ball; NAN if not certified."""
        T = self.beta(y) if kind == 1 else acb(0)
        ym = acb(y.mid())
        Tm = self.beta(ym) if kind == 1 else acb(0)
        # Newton at the midpoint (machine complex numbers, then a few ball steps)
        yc = complex(float(ym.real.mid()), float(ym.imag.mid()))
        tc = complex(float(Tm.real.mid()), float(Tm.imag.mid()))
        n = self.n
        bf = lambda s: (1 - s) ** n / (s ** n + (1 - s) ** n)
        # start from the real root at Re(y) (u is strictly decreasing on the reals), then follow
        # the analytic continuation to complex y by Newton
        yr = yc.real
        tr = bf(yr) if kind == 1 else 0.0
        lo_, hi_ = -0.25, 0.75
        for _ in range(80):
            mid_ = (lo_ + hi_) / 2
            if 2 * bf((mid_ + yr) / 2) - mid_ - tr > 0:
                lo_ = mid_
            else:
                hi_ = mid_
        xc = complex((lo_ + hi_) / 2, 0.0)
        for _ in range(50):
            q = (xc + yc) / 2
            F = 2 * bf(q) - xc - tc
            h = 1e-7
            Fd = (bf(q + h) - bf(q - h)) / (2 * h) - 1
            step = F / Fd
            xc -= step
            if abs(step) < 1e-15:
                break
        x = acb(xc.real, xc.imag)
        for _ in range(3):
            q = (x + ym) / 2
            x = acb((x - (2 * self.beta(q) - x - Tm) / (self.dbeta(q) - 1)).mid())
        # parametric interval Newton: N(X) = x - F(x; y) / F'(X; y) subset X
        rad = 1e-30 + 4 * (float(y.real.rad()) + float(y.imag.rad()))
        for _ in range(8):
            X = acb(arb(x.real.mid(), rad), arb(x.imag.mid(), rad))
            qX = (X + y) / 2
            q = (x + y) / 2
            if not (self.ok(qX) and self.ok(q)):
                return NAN
            F = 2 * self.beta(q) - x - T
            Fd = self.dbeta(qX) - 1
            if Fd.contains(0):
                return NAN
            Nx = x - F / Fd
            if X.contains(Nx):
                return Nx
            rad *= 4
        return NAN

    # ---- pattern functions (real y) ---------------------------------------------------------
    def patfun(self, y, c, kappa):
        return 2 * self.beta((c + y) / 2) - c - (self.beta(y) if kappa else 0)

    def beta_k(self, s, k):
        return self.acb_poly_eval(self.Pk[k], s) / self.acb_poly_eval(self.D, s) ** (k + 1)

    def patfun_k(self, y, c, kappa, k):
        """k-th derivative in y of 2 beta((c+y)/2) - c - kappa beta(y)."""
        v = 2 * self.beta_k((c + y) / 2, k) / 2 ** k - (self.beta_k(y, k) if kappa else 0)
        return v - c if k == 0 else v

    def I(self, y, pattern):
        """Inner integral on a piece. pattern = (A1 kind, A0 kind), each 'lo' | 'hi' | 'root'."""
        if not self.ok(y):
            return NAN
        by = self.beta(y)
        vals = []
        for kind, pat in ((1, pattern[0]), (0, pattern[1])):
            if pat == "lo":
                vals.append(acb(0))
            elif pat == "hi":
                vals.append(acb(0.5))
            else:
                r = self.root(y, kind)
                if not r.is_finite():
                    return NAN
                vals.append(r)
        A1, A0 = vals
        s0, s1 = (A0 + y) / 2, (A1 + y) / 2
        if not (self.ok(s0) and self.ok(s1)):
            return NAN
        return by * (acb(0.5) - A1) - 4 * (self.B(s0) - self.B(s1)) + (A0 * A0 - A1 * A1) / 2


def isolate(fk, lo: Fr, hi: Fr, width=Fr(1, 10**26)):
    """Rigorous localisation of the zeros of a real-analytic f on [lo, hi].

    fk(x, k) evaluates the k-th derivative (k = 0, 1, 2) at an acb ball x.  A cell X with
    midpoint m and half-width r is certified zero-free if the second-order Taylor enclosure
    f(m) + f'(m)[-r, r] + f''(X)[0, r^2]/2 excludes 0.  Returns disjoint rational brackets whose
    union contains every zero of f in [lo, hi]; uniqueness inside a bracket is not needed,
    because brackets are bounded crudely in the volume.
    """
    def q(x):
        return arb(fmpq(x.numerator, x.denominator))
    def ev(a, b):
        m, r = q((a + b) / 2), q((b - a) / 2)
        X = acb(q(a).union(q(b)))
        f0 = fk(acb(m), 0).real
        f1 = fk(acb(m), 1).real
        f2 = fk(X, 2).real
        rr = arb(0, 1) * r
        return f0 + f1 * rr + f2 * rr * rr / 2
    G = 4093  # prime, so no grid point is a 'nice' rational such as 1/2
    cells = [(lo + (hi - lo) * Fr(k, G), lo + (hi - lo) * Fr(k + 1, G)) for k in range(G)]
    while True:
        und = []
        for a, b in cells:
            v = ev(a, b)
            if not (v > 0 or v < 0):
                und.append((a, b))
        if not und or und[0][1] - und[0][0] <= width:
            break
        if len(und) > 2000:
            raise RuntimeError("too many undecided cells")
        cells = [c for a, b in und for c in ((a, (a + b) / 2), ((a + b) / 2, b))]
    # merge adjacent undecided cells
    out = []
    for a, b in und:
        if out and out[-1][1] >= a:
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def volume(M: int, prec=256, iprec=128, tol=1e-15):
    ctx.prec = prec
    md = Model(M)
    # pattern functions and their roots in y
    funs = {(c, k): (lambda y, c=c, k=k: md.patfun(y, acb(c), k)) for c in (0, 0.5) for k in (0, 1)}
    cuts = []
    for (c, kap) in funs:
        for a, b in isolate(lambda y, d, c=c, kap=kap: md.patfun_k(y, acb(c), kap, d), Fr(0), Fr(1)):
            cuts.append((a, b, (c, kap)))
    cuts.sort()
    pts = [Fr(0)] + [x for a, b, _ in cuts for x in (a, b)] + [Fr(1)]
    assert all(x < y for x, y in zip(pts, pts[1:])), "pattern changes too close"
    total = acb(0)
    crude = arb(0)
    pieces = []
    for i in range(0, len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        if i % 2 == 1:      # a tiny bracket around a pattern change: 0 <= I <= 1/2
            w = b - a
            crude += arb(fmpq(w.numerator, w.denominator)) * arb("0.25 +/- 0.25")
            continue
        m = (a + b) / 2
        ym = acb(arb(fmpq(m.numerator, m.denominator)))
        def kind(c, k):
            v = funs[(c, k)](ym).real
            assert v > 0 or v < 0
            return v
        # A1: u(a) = beta(y). u decreasing: if u(0) <= beta -> A1 = 0 ; if u(1/2) >= beta -> 1/2
        p1 = "lo" if kind(0, 1) < 0 else ("hi" if kind(0.5, 1) > 0 else "root")
        p0 = "lo" if kind(0, 0) < 0 else ("hi" if kind(0.5, 0) > 0 else "root")
        pat = (p1, p0)
        ctx.prec = iprec
        lo_, hi_ = arb(fmpq(a.numerator, a.denominator)), arb(fmpq(b.numerator, b.denominator))
        val = acb.integral(lambda y, _an: md.I(y, pat), lo_, hi_, rel_tol=tol, abs_tol=tol * 1e-4,
                           eval_limit=10**7, depth_limit=2000)
        ctx.prec = prec
        total += val
        pieces.append({"y": [str(a), str(b)], "pattern": pat, "value": val.real.str(20, radius=True)})
    V = total.real + crude
    return V, pieces, [[str(a), str(b), str(k)] for a, b, k in cuts]


def main(Ms=range(3, 11)):
    out = {"definition": "V_M = vol{(a,p1,p2) in [0,1/2]x[0,1]^2 : f_M(p1,p2) < 0 < f_M((a+p1)/2,(a+p2)/2)}",
           "method": "Arb (python-flint) acb.integral on analytic pieces; parametric interval Newton for implicit roots",
           "volumes": {}}
    for M in Ms:
        t = time.time()
        V, pieces, cuts = volume(M)
        out["volumes"][str(M)] = {"ball": V.str(25, radius=True), "mid": float(V.mid()),
                                  "rad": float(V.rad()), "seconds": round(time.time() - t, 1),
                                  "cuts": cuts, "pieces": pieces}
        print(M, V.str(20, radius=True), f"{time.time() - t:.1f}s", flush=True)
    (CERTS / "volumes_arb.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    import sys
    main([int(x) for x in sys.argv[1:]] or range(3, 11))
