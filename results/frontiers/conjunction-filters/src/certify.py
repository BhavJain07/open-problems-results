"""Certify filter counterexamples with interval arithmetic (mpmath iv).

For a pair (cat1, cat2) and an approximate time of closest approach:
  (1) SGP4 miss: interval SGP4 (sgp4_iv) at an exact rational time t* in the
      window -> enclosure of |r1 - r2|; certified if its upper end < D.
  (2) Apogee/perigee filter, convention K (a from TLE Kozai mean motion):
      enclosure of gap = max(q1,q2) - min(Q1,Q2); the filter with threshold D
      rejects for every pad < gap.lo - D.
      Convention Mw (SGP4 mean elements at window start and end, drag-projected
      band): same.
  (3) Orbit-path filter: certified MOID lower bound by branch and bound with
      the Lipschitz bound |d(E1,E2) - d(c1,c2)| <= a1|E1-c1| + a2|E2-c2|
      (|dr/dE| = a sqrt(1 - e^2 cos^2 E) <= a), centre values in iv.
Usage: python certify.py cat1 cat2 tca_s [moid]
Prints a JSON record.
"""
import sys, json, math
from fractions import Fraction
from mpmath import iv, mp
from scipy.optimize import minimize_scalar
from sgp4.api import Satrec, WGS72, jday
import catalog
import sgp4_iv as S
import filters as F

D = Fraction(5)
JD0, FR0 = jday(2026, 12, 12, 0, 0, 0)


def lookup(cat):
    for name, l1, l2, g in catalog.load():
        if l1[2:7] == cat:
            return name, l1, l2
    raise KeyError(cat)


def tsince(l1, t_s):
    """exact tsince (min) for window time t_s (Fraction seconds from T0)."""
    return t_s / 60 - catalog.days_from_window_start(l1) * 1440


def refine_tca(l1a, l2a, l1b, l2b, tca):
    sa, sb = Satrec.twoline2rv(l1a, l2a, WGS72), Satrec.twoline2rv(l1b, l2b, WGS72)

    def dist(ts):
        f = FR0 + ts / 86400.0
        _, r1, _ = sa.sgp4(JD0, f)
        _, r2, _ = sb.sgp4(JD0, f)
        return math.dist(r1, r2)
    res = minimize_scalar(dist, bounds=(tca - 2, tca + 2), method='bounded', options={'xatol': 1e-6})
    return res.x, res.fun


def miss(l1a, l2a, l1b, l2b, t_s):
    sa, sb = S.SatIV(l1a, l2a), S.SatIV(l1b, l2b)
    pa, _ = sa.position(S.I(tsince(l1a, t_s)))
    pb, _ = sb.position(S.I(tsince(l1b, t_s)))
    d = iv.sqrt(sum((x - y) ** 2 for x, y in zip(pa, pb)))
    return d, pa, pb


def kozai_band(l1, l2):
    f = S.parse_tle(l1, l2)
    n = S.I(f['n_revday']) * S.TWOPI / 86400          # rad/s
    a = iv.exp(iv.log(S.MU / n ** 2) / 3)
    e = S.I(f['ecco'])
    return a * (1 - e), a * (1 + e), a


def mean_band_window(l1, l2):
    s = S.SatIV(l1, l2)
    out = []
    for t_s in (Fraction(0), Fraction(7 * 86400)):
        m = s.mean_state(S.I(tsince(l1, t_s)))
        a = m['am'] * S.RE
        out.append((a * (1 - m['em']), a * (1 + m['em'])))
    q = iv.mpf([min(out[0][0].a, out[1][0].a), min(out[0][0].b, out[1][0].b)])
    Q = iv.mpf([max(out[0][1].a, out[1][1].a), max(out[0][1].b, out[1][1].b)])
    return q, Q


def ao_band(l1, l2):
    s = S.SatIV(l1, l2)
    a = s.ao * S.RE
    return a * (1 - s.ecco), a * (1 + s.ecco)


def osc_band_start(l1, l2):
    """osculating Kepler apsides of the SGP4 state at window start (mu WGS-72)."""
    s = S.SatIV(l1, l2)
    r, _ = s.position(S.I(tsince(l1, Fraction(0))))
    v = s.last_velocity
    rn = iv.sqrt(sum(x * x for x in r))
    v2 = sum(x * x for x in v)
    rv = sum(x * y for x, y in zip(r, v))
    a = 1 / (2 / rn - v2 / S.MU)
    ev = [((v2 - S.MU / rn) * x - rv * y) / S.MU for x, y in zip(r, v)]
    e = iv.sqrt(sum(x * x for x in ev))
    return a * (1 - e), a * (1 + e)


def gap_iv(b1, b2):
    q = iv.mpf([max(b1[0].a, b2[0].a), max(b1[0].b, b2[0].b)])
    Q = iv.mpf([min(b1[1].a, b2[1].a), min(b1[1].b, b2[1].b)])
    return q - Q


# ---------------------------------------------------------------- MOID
def kep_iv_K(l1, l2):
    f = S.parse_tle(l1, l2)
    _, _, a = kozai_band(l1, l2)
    deg = S.PI / 180
    return dict(a=a, e=S.I(f['ecco']), i=S.I(f['incl_deg']) * deg, node=S.I(f['node_deg']) * deg,
                argp=S.I(f['argp_deg']) * deg)


def kep_iv_mean(l1, l2, t_s):
    s = S.SatIV(l1, l2)
    m = s.mean_state(S.I(tsince(l1, t_s)))
    return dict(a=m['am'] * S.RE, e=m['em'], i=m['inclm'], node=m['nodem'], argp=m['argpm'])


def frame_iv(el):
    cO, sO = iv.cos(el['node']), iv.sin(el['node'])
    cw, sw = iv.cos(el['argp']), iv.sin(el['argp'])
    ci, si = iv.cos(el['i']), iv.sin(el['i'])
    P = (cO * cw - sO * sw * ci, sO * cw + cO * sw * ci, sw * si)
    Q = (-cO * sw - sO * cw * ci, -sO * sw + cO * cw * ci, cw * si)
    return P, Q, el['a'], el['a'] * iv.sqrt(1 - el['e'] ** 2), el['a'] * el['e']


def pt_iv(fr, E):
    P, Q, a, b, ae = fr
    x = a * iv.cos(E) - ae
    y = b * iv.sin(E)
    return tuple(x * p + y * q for p, q in zip(P, Q))


def moid_lower_bound(el1, el2, target, n0=64, maxboxes=3_000_000):
    """Prove MOID(el1, el2) > target (km).  Returns (proved, boxes, min centre
    distance seen).  Floats are used only to choose boxes; every pruning
    inequality is checked in interval arithmetic."""
    fr1, fr2 = frame_iv(el1), frame_iv(el2)
    L1 = float(el1['a'].b) * (1 + 1e-12)
    L2 = float(el2['a'].b) * (1 + 1e-12)
    tgt = iv.mpf(target)
    twopi = S.TWOPI
    # boxes as (k1, k2, level): centre ((k+1/2) 2pi/(n0 2^level))
    stack = [(i, j, 0) for i in range(n0) for j in range(n0)]
    # cache point evaluations per (k, level) for speed
    cache1, cache2 = {}, {}

    def P1(k, lev):
        key = (k, lev)
        if key not in cache1:
            E = (iv.mpf(2 * k + 1) / (2 * n0 * 2 ** lev)) * twopi
            cache1[key] = pt_iv(fr1, E)
        return cache1[key]

    def P2(k, lev):
        key = (k, lev)
        if key not in cache2:
            E = (iv.mpf(2 * k + 1) / (2 * n0 * 2 ** lev)) * twopi
            cache2[key] = pt_iv(fr2, E)
        return cache2[key]
    nbox = 0
    dmin_seen = float('inf')
    while stack:
        k1, k2, lev = stack.pop()
        nbox += 1
        if nbox > maxboxes:
            return False, nbox, dmin_seen
        p, q = P1(k1, lev), P2(k2, lev)
        d = iv.sqrt(sum((x - y) ** 2 for x, y in zip(p, q)))
        dmin_seen = min(dmin_seen, float(d.a))
        h = twopi / (2 * n0 * 2 ** lev)          # half width (interval)
        lb = d - (iv.mpf(L1) + iv.mpf(L2)) * h
        if lb.a > tgt.b:
            continue
        if d.b <= tgt.a:
            return False, nbox, dmin_seen      # a path point pair within target: cannot prove
        for a in (0, 1):
            for b in (0, 1):
                stack.append((2 * k1 + a, 2 * k2 + b, lev + 1))
    return True, nbox, dmin_seen


def main():
    c1, c2, tca = sys.argv[1], sys.argv[2], float(sys.argv[3])
    do_moid = len(sys.argv) > 4
    n1, l1a, l2a = lookup(c1)
    n2, l1b, l2b = lookup(c2)
    t_ref, d_float = refine_tca(l1a, l2a, l1b, l2b, tca)
    t_s = Fraction(round(t_ref * 1000), 1000)
    d, pa, pb = miss(l1a, l2a, l1b, l2b, t_s)
    rec = dict(cat1=c1, name1=n1, cat2=c2, name2=n2, t_s=str(t_s),
               utc_offset_days=float(t_s) / 86400, miss_lo=float(d.a), miss_hi=float(d.b),
               miss_certified_below_D=bool(d.b < 5), tle1=[l1a, l2a], tle2=[l1b, l2b],
               pos1=[[str(x.a), str(x.b)] for x in pa], pos2=[[str(x.a), str(x.b)] for x in pb])
    bK = gap_iv(kozai_band(l1a, l2a)[:2], kozai_band(l1b, l2b)[:2])
    rec['apK_gap_lo'] = float(bK.a)
    rec['apK_breaking_pad_lo'] = float(bK.a) - 5
    bB = gap_iv(ao_band(l1a, l2a), ao_band(l1b, l2b))
    rec['apB_breaking_pad_lo'] = float(bB.a) - 5
    bO = gap_iv(osc_band_start(l1a, l2a), osc_band_start(l1b, l2b))
    rec['apO0_breaking_pad_lo'] = float(bO.a) - 5
    bW = gap_iv(mean_band_window(l1a, l2a), mean_band_window(l1b, l2b))
    rec['apMw_gap_lo'] = float(bW.a)
    rec['apMw_breaking_pad_lo'] = float(bW.a) - 5
    if do_moid:
        target = float(sys.argv[4])
        out = {}
        convs = {'K': (kep_iv_K(l1a, l2a), kep_iv_K(l1b, l2b))}
        for tag, ts in (('M_s', 0), ('M_m', 302400), ('M_e', 604800)):
            convs[tag] = (kep_iv_mean(l1a, l2a, Fraction(ts)), kep_iv_mean(l1b, l2b, Fraction(ts)))
        for tag, (e1, e2) in convs.items():
            ok, nb, dm = moid_lower_bound(e1, e2, target)
            out[tag] = dict(proved_moid_gt=target if ok else None, boxes=nb, min_centre=dm)
        rec['moid'] = out
    print(json.dumps(rec, indent=1))


if __name__ == '__main__':
    main()
