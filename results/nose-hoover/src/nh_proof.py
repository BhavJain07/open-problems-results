"""Computer-assisted proof: the Nose-Hoover oscillator (Q = 1) has a KAM-stable (Moser twist)
elliptic periodic orbit, hence is not ergodic.

Flow: x' = p, p' = -x - z p, z' = (p^2-1)/Q.  Section S = {p = 0, x > 0} (crossed with p' = -x < 0).
Return map P(x, z).  Pipeline:
  1. CAPD (interval C^r Lohner) encloses P and its Taylor coefficients up to order 3 over boxes.
  2. Krawczyk operator proves a unique fixed point u* in a box U.
  3. det DP(u*) = 1 exactly (P preserves the smooth positive area form rho*x dx^dz, rho the
     Gibbs density, and u* is fixed), so |tr DP(u*)| < 2 gives eigenvalues exp(+-i theta).
  4. theta/(2 pi) is enclosed and shown to avoid 0, 1/4, 1/3, 1/2 (non-resonance up to order 4).
  5. Birkhoff normal form to order 3 in complex eigen-coordinates; twist coefficient
     tau = Im(c/lambda) enclosed and shown nonzero (sign is invariant under smooth conjugacy).
All arithmetic after CAPD is Arb ball arithmetic (python-flint).
"""
import hashlib
import os
import subprocess
import sys

import numpy as np
from flint import arb, acb, arb_mat, acb_mat, ctx

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '..', '..', 'three-body-kam', 'src'))
from kam import TPS, hull, subset_interior, monomials  # noqa: E402

ctx.prec = 160
HERE = os.path.dirname(os.path.abspath(__file__))
NHJET = os.path.join(HERE, 'nhjet')
CACHE = os.path.join(HERE, '..', 'work', 'cache')
os.makedirs(CACHE, exist_ok=True)


def out_bounds(x):
    import math
    return math.nextafter(float(x.lower()), -math.inf), math.nextafter(float(x.upper()), math.inf)


def run(box, Q=(1, 1), degree=3, order=20, nret=1):
    inp = '%d %d 1 %d %d %d\n' % (Q[0], Q[1], nret, degree, order)
    inp += ''.join('%s %s\n' % (float(a).hex(), float(b).hex()) for a, b in box)
    key = hashlib.sha1((repr(os.path.getmtime(NHJET)) + inp).encode()).hexdigest()[:16]
    fn = os.path.join(CACHE, key + '.out')
    if os.path.exists(fn):
        txt = open(fn).read()
    else:
        txt = subprocess.run([NHJET], input=inp, capture_output=True, text=True).stdout
        if not txt.startswith('OK'):
            raise RuntimeError(txt[:300])
        open(fn + '.in', 'w').write(inp)
        open(fn, 'w').write(txt)
    L = txt.split('\n')

    def iv(s):
        a, b = s.split()
        return hull(float.fromhex(a), float.fromhex(b))
    rt = iv(L[1])
    Y = [iv(L[2 + i]) for i in range(3)]
    co = {}
    i = 5
    while i < len(L) and L[i].startswith('M'):
        e = [0, 0, 0]
        for j in L[i].split()[1:]:
            e[int(j)] += 1
        co[tuple(e)] = [iv(L[i + 1 + k]) for k in range(3)]
        i += 4
    return rt, Y, co


def F(U, N, Q=(1, 1), nret=1):
    """TPS (2 vars u=(x,z), degree N) enclosing the return map at every point of box U."""
    box = [out_bounds(U[0]), (0.0, 0.0), out_bounds(U[1])]
    rt, Y, co = run(box, Q, max(N, 1), nret=nret)
    assert Y[1].contains(0)
    # embedding u -> (x, 0, z): nilpotent parts are the coordinate variables
    nl = [TPS(2, N, {(1, 0): arb(1)}), TPS(2, N, {}), TPS(2, N, {(0, 1): arb(1)})]
    out = [TPS.const(2, N, Y[0]), TPS.const(2, N, Y[2])]
    for e, vec in co.items():
        if sum(e) > N or e[1] > 0:
            continue
        m = TPS.const(2, N, arb(1))
        for j, k in enumerate(e):
            for _ in range(k):
                m = m * nl[j]
        out[0] = out[0] + m * vec[0]
        out[1] = out[1] + m * vec[2]
    return out, rt


def jac(T):
    return arb_mat([[T[i].coef((1, 0)), T[i].coef((0, 1))] for i in range(2)])


def krawczyk(u0, r, Q=(1, 1), nret=1):
    U = [arb(u0[i], r) for i in range(2)]
    T0, _ = F([arb(u0[0]), arb(u0[1])], 1, Q, nret)
    f0 = [T0[i].c0() - u0[i] for i in range(2)]
    TU, rt = F(U, 1, Q, nret)
    A = jac(TU) - arb_mat([[1, 0], [0, 1]])
    Am = np.array([[float(A[i, j].mid()) for j in range(2)] for i in range(2)])
    C = np.linalg.inv(Am)
    Ca = arb_mat([[arb(float(C[i, j])) for j in range(2)] for i in range(2)])
    M = arb_mat([[1, 0], [0, 1]]) - Ca * A
    v = Ca * arb_mat([[f0[0]], [f0[1]]])
    w = M * arb_mat([[arb(0, r)], [arb(0, r)]])
    K = [arb(u0[i]) - v[i, 0] + w[i, 0] for i in range(2)]
    ok = all(subset_interior(K[i], U[i]) for i in range(2))
    return ok, K, U, rt


def normal_form_2d(T):
    """T: 2 TPS (degree 3) of the map at the fixed point (enclosure). Returns lambda, theta/2pi,
    twist tau = Im(c/lambda), Re(c/lambda) (must contain 0), where the BNF reads
    z -> lambda z (1 + (c/lambda)|z|^2) + O(4)."""
    A = jac(T)
    tr = A[0, 0] + A[1, 1]
    # det DP(u*) = 1 exactly (see module doc); eigenvalue lambda = tr/2 + i sqrt(1 - tr^2/4)
    assert (tr < 2) and (tr > -2), 'not elliptic'
    cs = tr / 2
    sn = (1 - cs * cs).sqrt()
    lam = acb(cs, sn)
    theta = arb.atan2(sn, cs) / (2 * arb.pi())
    # eigenvector of A for lambda: v = (A01, lambda - A00) (A01 != 0)
    assert not A[0, 1].contains(0)
    v = [acb(A[0, 1]), lam - A[0, 0]]
    vb = [x.conjugate() for x in v]
    Vm = acb_mat([[v[0], vb[0]], [v[1], vb[1]]])
    Vi = Vm.inv()
    N = 3
    Z = [TPS(2, N, {(1, 0): Vm[i, 0], (0, 1): Vm[i, 1]}) for i in range(2)]
    G = [t.nil() for t in T]
    Gz = [TPS(2, N, {}), TPS(2, N, {})]
    for i in range(2):
        for e, c in G[i].c.items():
            m = TPS.const(2, N, acb(1))
            for j, k in enumerate(e):
                for _ in range(k):
                    m = m * Z[j]
            Gz[i] = Gz[i] + m * acb(c)
    Fz = [Gz[0] * Vi[i, 0] + Gz[1] * Vi[i, 1] for i in range(2)]
    Lv = [lam, lam.conjugate()]
    lin_off = [Fz[0].coef((0, 1)), Fz[1].coef((1, 0))]
    F2 = [{e: Fz[i].coef(e) for e in monomials(2, 2)} for i in range(2)]
    F3 = [{e: Fz[i].coef(e) for e in monomials(2, 3)} for i in range(2)]

    def lp(e):
        return Lv[0] ** e[0] * Lv[1] ** e[1]
    h2 = [{e: F2[i][e] / (lp(e) - Lv[i]) for e in F2[i]} for i in range(2)]
    for i in range(2):
        for e in F2[i]:
            assert not (lp(e) - Lv[i]).contains(0)
    # resonant cubic coefficient of z^2 zbar in component 0: G3 = F3 + DF2.h2
    c = F3[0][(2, 1)]
    for e, a in F2[0].items():
        for j in range(2):
            if e[j] == 0:
                continue
            de = list(e)
            de[j] -= 1
            for e2, b in h2[j].items():
                if tuple(x + y for x, y in zip(de, e2)) == (2, 1):
                    c += a * e[j] * b
    q = c / lam
    return dict(tr=tr, lam=lam, theta=theta, c=c, tau=q.imag, re=q.real, lin_off=lin_off)


def report(name, u0, r, Q=(1, 1), nret=1):
    print('=' * 70)
    print(name, ' Q =', Q, ' u0 =', u0, ' r =', r)
    ok, K, U, rt = krawczyk(u0, r, Q, nret)
    print('Krawczyk K(U) subset int U:', ok)
    if not ok:
        for i in range(2):
            print('  K', K[i].str(10, radius=True), ' U', U[i].str(10, radius=True))
        return None
    print('  fixed point x* in', K[0].str(15, radius=True))
    print('              z* in', K[1].str(15, radius=True))
    print('  return time over U in', rt.str(12, radius=True))
    Ks = [K[i].intersection(U[i]) for i in range(2)]
    T, _ = F(Ks, 3, Q, nret)
    nf = normal_form_2d(T)
    th = nf['theta']
    print('  trace DP(u*) in', nf['tr'].str(12, radius=True))
    print('  rotation number theta/2pi in', th.str(12, radius=True))
    nonres = all(not (th * k - j).contains(0) for k in (1, 2, 3, 4) for j in range(0, 5))
    print('  non-resonant up to order 4 (k*theta/2pi not integer, k=1..4):', nonres)
    print('  twist tau = Im(c/lambda) in', nf['tau'].str(10, radius=True))
    print('  Re(c/lambda) in', nf['re'].str(5, radius=True), '(must contain 0: sanity check)')
    print('  off-diagonal linear terms in z-coords:', [x.str(3, radius=True) for x in nf['lin_off']])
    tw = not nf['tau'].contains(0)
    print('  TWIST NONZERO:', tw)
    verdict = ok and nonres and tw and nf['re'].contains(0)
    print('  ALL HYPOTHESES OF MOSER TWIST THEOREM VERIFIED:', verdict)
    return dict(K=K, nf=nf, ok=verdict, rt=rt)


if __name__ == '__main__':
    report('NH Q=1 primary elliptic orbit', [1.21445265, 0.0], 1e-7)
