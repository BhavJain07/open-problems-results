"""Independent (non-rigorous, float64) recomputation for the audit.

Written from scratch; does not import anything from ../src or three-body-kam.
 * Own Taylor-series ODE integrator whose coefficients are 3-jets in (dx, dz) (automatic
   differentiation), so the Poincare map P and its derivatives up to order 3 come out directly.
 * Own section-crossing solve in jet arithmetic (return time as a jet).
 * Newton for the fixed point, monodromy, comparison of all Taylor coefficients with CAPD.
 * Transformation to EXACT area-preserving coordinates X = exp(-z^2/2)(exp(-x*^2/2)-exp(-x^2/2)),
   Z = z (dX^dZ = x exp(-(x^2+z^2)/2) dx^dz), own Birkhoff normal form there, intrinsic twist
   d(rotation number)/d(omega-area).
"""
import itertools
import math
import sys

import numpy as np

DEG = 3
MON = [(a, b) for d in range(DEG + 1) for a in range(d, -1, -1) for b in [d - a]]
IDX = {m: i for i, m in enumerate(MON)}
NM = len(MON)
MT = np.zeros((NM, NM, NM))
for i, (a, b) in enumerate(MON):
    for j, (c, d) in enumerate(MON):
        if a + b + c + d <= DEG:
            MT[i, j, IDX[(a + c, b + d)]] = 1.0


def jmul(A, B):
    return np.einsum('i,j,ijk->k', A, B, MT)


def jconst(c):
    v = np.zeros(NM); v[0] = c; return v


def taylor_coeffs(x, p, z, N, Qinv=1.0):
    """x,p,z: jets (NM,) at step start. Returns arrays (N+1, NM) of time-Taylor coefficients."""
    X = np.zeros((N + 1, NM)); P = np.zeros((N + 1, NM)); Z = np.zeros((N + 1, NM))
    X[0], P[0], Z[0] = x, p, z
    for k in range(N):
        zp = sum(jmul(Z[j], P[k - j]) for j in range(k + 1))
        pp = sum(jmul(P[j], P[k - j]) for j in range(k + 1))
        X[k + 1] = P[k] / (k + 1)
        P[k + 1] = (-X[k] - zp) / (k + 1)
        Z[k + 1] = (pp - (jconst(1.0) if k == 0 else 0)) * Qinv / (k + 1)
    return X, P, Z


def ev(C, h):
    """evaluate time series with scalar h (Horner)."""
    r = C[-1].copy()
    for k in range(len(C) - 2, -1, -1):
        r = r * h + C[k]
    return r


def evj(C, s):
    """evaluate time series at jet-valued time s."""
    r = C[-1].copy()
    for k in range(len(C) - 2, -1, -1):
        r = jmul(r, s) + C[k]
    return r


def deriv(C):
    return np.array([(k) * C[k] for k in range(1, len(C))])


def return_map(x0, z0, h=0.05, N=24, Qinv=1.0, jets=True):
    x = jconst(x0); z = jconst(z0); p = jconst(0.0)
    if jets:
        x[IDX[(1, 0)]] = 1.0; z[IDX[(0, 1)]] = 1.0
    t = 0.0
    seen_neg = False
    while t < 100:
        X, P, Z = taylor_coeffs(x, p, z, N, Qinv)
        p_end = ev(P[:, 0], h)
        pc = P[:, 0]
        # look for + -> - crossing of the centre p inside (0, h]
        hs = np.linspace(0, h, 41)
        vals = [ev(pc, s) for s in hs]
        if t == 0.0:
            vals[0] = -1e-300  # we start on the section going down
        hit = None
        for i in range(1, len(hs)):
            if vals[i - 1] > 0 and vals[i] <= 0:
                hit = (hs[i - 1], hs[i]); break
        if hit is not None:
            s = 0.5 * (hit[0] + hit[1])
            dpc = deriv(pc)
            for _ in range(60):
                s_new = s - ev(pc, s) / ev(dpc, s)
                if abs(s_new - s) < 1e-17:
                    s = s_new; break
                s = s_new
            # jet correction: time = s + sig(d), sig has no constant term
            fp = ev(dpc, s)
            sig = np.zeros(NM)
            for _ in range(DEG + 3):
                tt = sig.copy(); tt[0] += s
                val = evj(P, tt)
                sig = sig - val / fp
                sig[0] = 0.0
            tt = sig.copy(); tt[0] += s
            return evj(X, tt), evj(Z, tt), t + s, tt
        x, p, z = ev(X, h), ev(P, h), ev(Z, h)
        t += h
    raise RuntimeError('no return')


def newton(u0, **kw):
    u = np.array(u0, float)
    for it in range(12):
        X, Z, T, _ = return_map(u[0], u[1], **kw)
        J = np.array([[X[IDX[(1, 0)]], X[IDX[(0, 1)]]], [Z[IDX[(1, 0)]], Z[IDX[(0, 1)]]]])
        r = np.array([X[0], Z[0]]) - u
        du = np.linalg.solve(J - np.eye(2), -r)
        u = u + du
        if np.max(abs(du)) < 1e-15:
            break
    X, Z, T, _ = return_map(u[0], u[1], **kw)
    return u, X, Z, T, np.linalg.norm(np.array([X[0], Z[0]]) - u)


# ---------------------------------------------------------- generic small polynomial algebra
class Poly:
    """dict {(a,b): complex} truncated at total degree DEG, 2 vars."""
    def __init__(self, c=None):
        self.c = {k: v for k, v in (c or {}).items()}

    def __add__(self, o):
        r = dict(self.c)
        for k, v in o.c.items():
            r[k] = r.get(k, 0) + v
        return Poly(r)

    def __sub__(self, o):
        return self + o.scale(-1)

    def scale(self, s):
        return Poly({k: v * s for k, v in self.c.items()})

    def __mul__(self, o):
        r = {}
        for (a, b), v in self.c.items():
            for (c, d), w in o.c.items():
                if a + b + c + d <= DEG:
                    r[(a + c, b + d)] = r.get((a + c, b + d), 0) + v * w
        return Poly(r)

    def pow(self, k):
        r = Poly({(0, 0): 1})
        for _ in range(k):
            r = r * self
        return r

    def get(self, k):
        return self.c.get(k, 0)


def compose(F, G):
    """F(G1, G2) where F is a Poly in 2 vars, G = (G1, G2) Polys without constant terms."""
    r = Poly()
    for (a, b), v in F.c.items():
        r = r + (G[0].pow(a) * G[1].pow(b)).scale(v)
    return r


def jet2poly(J):
    return Poly({m: J[i] for i, m in enumerate(MON) if i > 0})


def analysis(name, u0):
    u, Xj, Zj, T, res = newton(u0)
    xs, zs = u
    print('=' * 60); print(name)
    print('fixed point x* = %.15f  z* = %.3e  residual %.1e  period %.12f' % (xs, zs, res, T))
    A = np.array([[Xj[IDX[(1, 0)]], Xj[IDX[(0, 1)]]], [Zj[IDX[(1, 0)]], Zj[IDX[(0, 1)]]]])
    print('monodromy (section) A =\n', A)
    print('det A = %.15f   trace = %.15f' % (np.linalg.det(A), np.trace(A)))
    th = math.acos(np.trace(A) / 2) / (2 * math.pi)
    print('theta/2pi = %.14f' % th)
    for m in MON[3:]:
        print('  coef', m, '%.10f %.10f' % (Xj[IDX[m]], Zj[IDX[m]]))
    # ---- exact area-preserving coordinates
    # X = e^{-z^2/2}(e^{-x*^2/2} - e^{-x^2/2}), Z = z, centred at fixed point (x*, z*~0).
    # Build Phi (dx,dz) -> (dX,dZ) and Phi^{-1} as polynomials by numerical Taylor expansion
    # (closed-form derivatives via 1D series).
    zc = zs
    ex = math.exp(-xs ** 2 / 2)

    def Phi_poly():
        # e^{-(x*+dx)^2/2} = ex * e^{-x* dx - dx^2/2}; e^{-(zc+dz)^2/2} = ez * e^{-zc dz - dz^2/2}
        ez = math.exp(-zc ** 2 / 2)
        ux = Poly({(1, 0): -xs, (2, 0): -0.5})
        uz = Poly({(0, 1): -zc, (0, 2): -0.5})
        def expp(U):
            r = Poly({(0, 0): 1}); t = Poly({(0, 0): 1})
            for k in range(1, DEG + 1):
                t = (t * U).scale(1.0 / k); r = r + t
            return r
        Ex = expp(ux).scale(ex); Ez = expp(uz).scale(ez)
        X = (Ez * (Poly({(0, 0): ex}) - Ex))
        X.c.pop((0, 0), None)
        X0 = ez * (ex - ex)
        return [X, Poly({(0, 1): 1})]
    Phi = Phi_poly()
    # invert Phi by fixed-point iteration: Phi(Psi(w)) = w, Psi = L^{-1}(w - N(Psi))
    L = np.array([[Phi[0].get((1, 0)), Phi[0].get((0, 1))], [Phi[1].get((1, 0)), Phi[1].get((0, 1))]])
    Li = np.linalg.inv(L)
    w = [Poly({(1, 0): 1}), Poly({(0, 1): 1})]
    Psi = [Poly({(1, 0): Li[0, 0], (0, 1): Li[0, 1]}), Poly({(1, 0): Li[1, 0], (0, 1): Li[1, 1]})]
    Nl = [Poly({k: v for k, v in Phi[i].c.items() if sum(k) >= 2}) for i in range(2)]
    for _ in range(DEG + 2):
        NN = [compose(Nl[i], Psi) for i in range(2)]
        rhs = [w[i] - NN[i] for i in range(2)]
        Psi = [rhs[0].scale(Li[0, 0]) + rhs[1].scale(Li[0, 1]), rhs[0].scale(Li[1, 0]) + rhs[1].scale(Li[1, 1])]
    Pm = [jet2poly(Xj), jet2poly(Zj)]
    # map in (X,Z): M = Phi o P o Psi  (P centred: P(u*+d) - u* has no const term)
    M = [compose(Phi[i], [compose(Pm[0], Psi), compose(Pm[1], Psi)]) for i in range(2)]
    B = np.array([[M[i].get((1, 0)).real, M[i].get((0, 1)).real] for i in range(2)])
    print('area-preserving coords: det of linear part = %.15f' % np.linalg.det(B))
    # check area preservation of the 3-jet: Jacobian determinant of M up to degree 2
    def d(Pl, j):
        r = {}
        for (a, b), v in Pl.c.items():
            e = (a, b)[j]
            if e:
                k = (a - 1, b) if j == 0 else (a, b - 1)
                r[k] = r.get(k, 0) + e * v
        return Poly(r)
    Jdet = d(M[0], 0) * d(M[1], 1) - d(M[0], 1) * d(M[1], 0)
    print('Jacobian det of 3-jet in (X,Z) (deg<=2 terms):', {k: round(abs(v), 12) for k, v in Jdet.c.items() if sum(k) <= 2})
    # ---- own BNF in (X,Z): eigenvector normalised so |z|=r circle has area pi r^2
    ew, evv = np.linalg.eig(B)
    k = int(np.argmax(ew.imag))
    lam = ew[k]; v = evv[:, k]
    D = v[0].real * v[1].imag - v[1].real * v[0].imag  # det(Re v, Im v)
    v = v / math.sqrt(4 * abs(D))
    if D < 0:  # keep orientation: dX^dZ = (i/2) dz^dzbar <=> det(Re v, Im v) = -1/4 here
        pass
    # y = v z + conj(v) zbar
    Y = [Poly({(1, 0): v[i], (0, 1): np.conj(v[i])}) for i in range(2)]
    Vm = np.array([[v[0], np.conj(v[0])], [v[1], np.conj(v[1])]])
    Vi = np.linalg.inv(Vm)
    My = [compose(M[i], Y) for i in range(2)]
    G = [My[0].scale(Vi[j, 0]) + My[1].scale(Vi[j, 1]) for j in range(2)]  # G[0]: z-component
    lams = (lam, np.conj(lam))
    print('lambda = %s |lambda| = %.15f  lin z-coef %s' % (lam, abs(lam), G[0].get((1, 0))))
    # Kill quadratic terms by z -> z + h(z,zb): h_{j,m} = G2_{j,m}/(lam^m - lam_j); resonant cubic
    # coefficient then = G3[z^2 zb] + sum over quadratic-quadratic interactions.  Done here by
    # explicit conjugation with polynomials and reading off the coefficient (different route from
    # the closed formula used in src/nh_proof.py).
    H = []
    for j in range(2):
        h = {}
        for m in [(2, 0), (1, 1), (0, 2)]:
            h[m] = G[j].get(m) / (lams[0] ** m[0] * lams[1] ** m[1] - lams[j])
        H.append(Poly(h))
    Phi2 = [Poly({(1, 0): 1}) + H[0], Poly({(0, 1): 1}) + H[1]]
    # inverse of Phi2 to degree 3: w - h(w) + Dh(w) h(w)
    inv = [Poly({(1, 0): 1}), Poly({(0, 1): 1})]
    for _ in range(4):
        hh = [compose(H[i], inv) for i in range(2)]
        inv = [Poly({(1, 0): 1}) - hh[0], Poly({(0, 1): 1}) - hh[1]]
    Gn = [compose(G[i], Phi2) for i in range(2)]
    Gn = [compose(Gn_i, []) if False else Gn_i for Gn_i in Gn]
    Gc = [compose(inv[i], Gn) for i in range(2)]
    print('after conjugation, quadratic coefs (should be ~0):', [abs(Gc[0].get(m)) for m in [(2, 0), (1, 1), (0, 2)]])
    c = Gc[0].get((2, 1))
    q = c / lam
    print('resonant cubic c = %s ; q = c/lambda = %s' % (c, q))
    twist_intr = q.imag / (2 * math.pi ** 2)
    print('Re q / |q| = %.2e (must be ~0 in area-preserving coords)' % (abs(q.real) / abs(q)))
    print('INTRINSIC twist d rho / d A (A = omega-area) = %.10f' % twist_intr)
    return dict(u=u, A=A, T=T, th=th, lam=lam, q=q, twist=twist_intr, P=(Xj, Zj))


if __name__ == '__main__':
    out = {}
    for name, u0 in [('g1', [1.21445265, 0.0]), ('g2', [2.80267256, 0.0])]:
        out[name] = analysis(name, u0)
    np.save('indep_out.npy', out, allow_pickle=True)
