"""Certify a counterexample to the sampled-envelope apogee/perigee filter:
band = [min, max] SGP4 radius at window times 0, STEP, 2 STEP, ... (minutes),
evaluated in interval arithmetic; plus the certified SGP4 miss."""
import sys, json
from fractions import Fraction
from mpmath import iv
import certify as C, sgp4_iv as S

def sampled_band(l1, l2, step):
    s = S.SatIV(l1, l2)
    lo = hi = None
    k = 0
    while k * step <= 7 * 1440:
        p, _ = s.position(S.I(C.tsince(l1, Fraction(k * step * 60))))
        r = iv.sqrt(sum(x * x for x in p))
        lo = r if lo is None else iv.mpf([min(lo.a, r.a), min(lo.b, r.b)])
        hi = r if hi is None else iv.mpf([max(hi.a, r.a), max(hi.b, r.b)])
        k += 1
    return lo, hi

c1, c2, tca, step = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
n1, l1a, l2a = C.lookup(c1); n2, l1b, l2b = C.lookup(c2)
t_ref, _ = C.refine_tca(l1a, l2a, l1b, l2b, tca)
t_s = Fraction(round(t_ref * 1000), 1000)
d, pa, pb = C.miss(l1a, l2a, l1b, l2b, t_s)
g = C.gap_iv(sampled_band(l1a, l2a, step), sampled_band(l1b, l2b, step))
print(json.dumps(dict(cat1=c1, name1=n1, cat2=c2, name2=n2, t_s=str(t_s), miss_hi=float(d.b),
      step_min=step, sampled_gap_lo=float(g.a), breaking_pad_lo=float(g.a) - 5,
      tle1=[l1a, l2a], tle2=[l1b, l2b]), indent=1))
