"""Rigorous per-object SGP4 radial envelope over the 7-day window, following
the closed form proved in Lean (Formal/Conjunction/SGP4Envelope.lean,
theorem mrt_envelope + el_le + position_norm_envelope).

Per object (interval arithmetic, mpmath iv):
  tsince range [t0,t1] of the window (exact epochs)
  Amin, Amax : hull of am(t) = ao*tempa(t)^2 over [t0,t1] (64 interval pieces)
  emax       : max(ecco - bstar*cc4*t + |bstar*cc5|*(1+|sin mo|), 1e-6) (non-isimp),
               max(ecco - bstar*cc4*t, 1e-6) (isimp)          [hull over t]
  Emax       : emax + |aycof| / (Amin (1 - emax^2))           (lemma el_le)
  rmin, rmax : the closed form of mrt_envelope, times RE.
Output: results/envelope.csv  cat, rmin_km, rmax_km, qK, QK (TLE-Kozai band)
"""
import sys, math
from fractions import Fraction
from mpmath import iv
from sgp4.api import Satrec, WGS72
import catalog
import sgp4_iv as S
import filters as F

WIN0 = Fraction(0)
WIN1 = Fraction(catalog.WINDOW_DAYS)


def envelope(l1, l2, npieces=64):
    s = S.SatIV(l1, l2)
    de = catalog.days_from_window_start(l1)          # epoch - T0 (days)
    t0 = (WIN0 - de) * 1440                          # tsince at window start (min)
    t1 = (WIN1 - de) * 1440
    ao = S.pow23(S.XKE / s.no_unkozai)
    Amin = Amax = None
    emax = None
    for k in range(npieces):
        a = t0 + (t1 - t0) * Fraction(k, npieces)
        b = t0 + (t1 - t0) * Fraction(k + 1, npieces)
        T = iv.mpf([S.I(a).a, S.I(b).b])
        tempa = 1 - s.cc1 * T
        if s.isimp != 1:
            tempa = tempa - s.d2 * T ** 2 - s.d3 * T ** 3 - s.d4 * T ** 4
        am = ao * tempa ** 2
        if s.isimp != 1:
            em = s.ecco - s.bstar * s.cc4 * T + abs(s.bstar * s.cc5) * (1 + abs(s.sinmao))
        else:
            em = s.ecco - s.bstar * s.cc4 * T
        Amin = am.a if Amin is None else min(Amin, am.a)
        Amax = am.b if Amax is None else max(Amax, am.b)
        emax = em.b if emax is None else max(emax, em.b)
    Amin, Amax = iv.mpf(Amin), iv.mpf(Amax)
    emax = iv.mpf(max(emax, iv.mpf('1e-6').b))
    Emax = emax + abs(s.aycof) / (Amin * (1 - emax ** 2))
    Emax = iv.mpf(Emax.b)
    assert Emax.b < 1
    j2, con41, x1 = S.J2, s.con41, s.x1mth2
    plmin = Amin * (1 - Emax ** 2)
    bmin = iv.sqrt(1 - Emax ** 2)
    Sx = S.I('0.25') * j2 * x1 / plmin
    if con41.a >= 0:
        kU = S.I('0.75') * j2 * con41 / plmin ** 2
        kL = S.I('0.75') * j2 * con41 * bmin / Amax ** 2
    elif con41.b < 0:
        kU = S.I('0.75') * j2 * con41 * bmin / Amax ** 2
        kL = S.I('0.75') * j2 * con41 / plmin ** 2
    else:
        raise ValueError('con41 sign undecided')
    rmin = (Amin * (1 - Emax) * (1 - kU) - Sx) * S.RE
    rmax = (Amax * (1 + Emax) * (1 - kL) + Sx) * S.RE
    return float(rmin.a), float(rmax.b), dict(Amin=float(Amin.a), Amax=float(Amax.b),
                                              Emax=float(Emax.b), t0=float(t0), t1=float(t1))


def main(out):
    objs = catalog.load()
    with open(out, 'w') as f:
        f.write('cat,rmin_km,rmax_km,qK,QK,Amin_er,Amax_er,Emax\n')
        for n, (name, l1, l2, g) in enumerate(objs):
            sat = Satrec.twoline2rv(l1, l2, WGS72)
            if sat.method != 'n':
                continue
            try:
                rmin, rmax, info = envelope(l1, l2)
            except (ValueError, AssertionError) as e:
                print('skip', l1[2:7], e, flush=True)
                continue
            qK, QK = F.apsides_K(sat)
            f.write('%s,%.6f,%.6f,%.6f,%.6f,%.12f,%.12f,%.9f\n' % (
                l1[2:7], rmin, rmax, qK, QK, info['Amin'], info['Amax'], info['Emax']))
            if n % 2000 == 0:
                print(n, flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
