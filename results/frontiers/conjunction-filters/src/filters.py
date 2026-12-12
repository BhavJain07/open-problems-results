"""Floating-point implementations of the classical pre-filters, used for the
survey (every reported counterexample is re-certified in certify.py).

Element conventions ("what a filter implementation feeds in"):
  K  : TLE mean elements read as Kepler elements, a from the TLE (Kozai) mean
       motion by Kepler's third law  a = (mu/n^2)^(1/3)   [most common]
  B  : SGP4's un-Kozai'd semi-major axis ao = (xke/no'')^(2/3) with TLE e
       (this is what python-sgp4 exposes as Satrec.alta / Satrec.altp)
  M(t): SGP4's internal secular+drag mean elements at time t (am, em, ...)
  O(t): osculating Kepler elements of the SGP4 state vector at time t

Apogee/perigee filter (Hoots, Crawford & Roehrich 1984): with q = larger
perigee radius, Q = smaller apogee radius, reject when q - Q > D + pad.
Orbit-path filter (idealised): reject when MOID(K1,K2) > D + pad.
"""
import math
import numpy as np
from scipy.optimize import minimize

MU = 398600.8          # WGS-72, km^3/s^2
RE = 6378.135


def a_kozai(sat):
    n = sat.no_kozai / 60.0      # rad/s
    return (MU / n ** 2) ** (1.0 / 3.0)


def apsides_K(sat):
    a = a_kozai(sat)
    return a * (1 - sat.ecco), a * (1 + sat.ecco)


def apsides_B(sat):
    return (sat.altp + 1) * RE, (sat.alta + 1) * RE


def mean_elements_at(sat, jd, fr):
    e, r, v = sat.sgp4(jd, fr)
    if e:
        return None
    return dict(a=sat.am * RE, e=sat.em, i=sat.im, node=sat.Om, argp=sat.om, M=sat.mm)


def osc_elements_at(sat, jd, fr):
    e, r, v = sat.sgp4(jd, fr)
    if e:
        return None
    return rv2coe(np.array(r), np.array(v))


def rv2coe(r, v, mu=MU):
    rn, vn = np.linalg.norm(r), np.linalg.norm(v)
    h = np.cross(r, v)
    hn = np.linalg.norm(h)
    nvec = np.cross([0, 0, 1.0], h)
    nn = np.linalg.norm(nvec)
    evec = ((vn ** 2 - mu / rn) * r - np.dot(r, v) * v) / mu
    e = np.linalg.norm(evec)
    energy = vn ** 2 / 2 - mu / rn
    a = -mu / (2 * energy)
    i = math.acos(h[2] / hn)
    node = math.atan2(nvec[1], nvec[0])
    argp = math.atan2(np.dot(np.cross(nvec, evec), h) / hn, np.dot(nvec, evec)) if e > 1e-12 else 0.0
    nu = math.atan2(np.dot(np.cross(evec, r), h) / hn, np.dot(evec, r)) if e > 1e-12 else 0.0
    E = 2 * math.atan2(math.sqrt(1 - e) * math.sin(nu / 2), math.sqrt(1 + e) * math.cos(nu / 2))
    M = E - e * math.sin(E)
    return dict(a=a, e=e, i=i, node=node, argp=argp, M=M)


def kep_K(sat):
    return dict(a=a_kozai(sat), e=sat.ecco, i=sat.inclo, node=sat.nodeo, argp=sat.argpo, M=sat.mo)


def frame(el):
    cO, sO = math.cos(el['node']), math.sin(el['node'])
    cw, sw = math.cos(el['argp']), math.sin(el['argp'])
    ci, si = math.cos(el['i']), math.sin(el['i'])
    P = np.array([cO * cw - sO * sw * ci, sO * cw + cO * sw * ci, sw * si])
    Q = np.array([-cO * sw - sO * cw * ci, -sO * sw + cO * cw * ci, cw * si])
    return P, Q


def path_point(el, E, PQ=None):
    P, Q = PQ if PQ is not None else frame(el)
    a, e = el['a'], el['e']
    x = a * (np.cos(E) - e)
    y = a * math.sqrt(1 - e * e) * np.sin(E)
    return np.multiply.outer(x, P) + np.multiply.outer(y, Q)


def moid(el1, el2, ngrid=360, nseed=6):
    """Minimum distance between two Kepler ellipses (float, grid + local
    refinement).  Returns (moid, E1, E2)."""
    PQ1, PQ2 = frame(el1), frame(el2)
    g = np.linspace(0, 2 * np.pi, ngrid, endpoint=False)
    X1 = path_point(el1, g, PQ1)
    X2 = path_point(el2, g, PQ2)
    D = np.sqrt(((X1[:, None, :] - X2[None, :, :]) ** 2).sum(-1))
    flat = np.argsort(D, axis=None)[:200]
    seeds = []
    for f in flat:
        i, j = divmod(int(f), ngrid)
        if all(min(abs(i - a), ngrid - abs(i - a)) + min(abs(j - b), ngrid - abs(j - b)) > 8
               for a, b in seeds):
            seeds.append((i, j))
        if len(seeds) >= nseed:
            break
    best = (np.inf, 0, 0)

    def f(x):
        return float(np.linalg.norm(path_point(el1, x[0], PQ1) - path_point(el2, x[1], PQ2)))
    for i, j in seeds:
        res = minimize(f, [g[i], g[j]], method='Nelder-Mead',
                       options={'xatol': 1e-10, 'fatol': 1e-9, 'maxiter': 4000})
        if res.fun < best[0]:
            best = (res.fun, res.x[0], res.x[1])
    return best


def gap(q1Q1, q2Q2):
    (q1, Q1), (q2, Q2) = q1Q1, q2Q2
    return max(q1, q2) - min(Q1, Q2)
