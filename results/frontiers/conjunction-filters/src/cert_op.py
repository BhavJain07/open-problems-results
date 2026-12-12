"""Certify orbit-path filter counterexamples: certified SGP4 miss < 5 km and
certified MOID lower bounds (> target km) for the requested element
conventions: K (TLE epoch elements, Kozai a), Ms/Mm/Me (SGP4 mean elements at
window start / middle / end), Mt (SGP4 mean elements at the certified time t*).
Usage: cert_op.py cat1 cat2 tca_s target conv[,conv...]"""
import sys, json, time
from fractions import Fraction
import certify as C

c1, c2, tca, target, convs = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5].split(',')
n1, l1a, l2a = C.lookup(c1); n2, l1b, l2b = C.lookup(c2)
t_ref, _ = C.refine_tca(l1a, l2a, l1b, l2b, tca)
t_s = Fraction(round(t_ref * 1000), 1000)
d, pa, pb = C.miss(l1a, l2a, l1b, l2b, t_s)
rec = dict(cat1=c1, name1=n1, cat2=c2, name2=n2, t_s=str(t_s), miss_hi=float(d.b), target_km=target,
           tle1=[l1a, l2a], tle2=[l1b, l2b], moid={})
times = {'Ms': Fraction(0), 'Mm': Fraction(302400), 'Me': Fraction(604800), 'Mt': t_s}
for cv in convs:
    if cv == 'K':
        e1, e2 = C.kep_iv_K(l1a, l2a), C.kep_iv_K(l1b, l2b)
    else:
        e1, e2 = C.kep_iv_mean(l1a, l2a, times[cv]), C.kep_iv_mean(l1b, l2b, times[cv])
    t0 = time.time()
    ok, nb, dm = C.moid_lower_bound(e1, e2, target)
    rec['moid'][cv] = dict(proved_gt_target=ok, boxes=nb, min_centre_km=dm, sec=round(time.time() - t0, 1))
rec['breaking_pad_certified'] = (target - 5) if all(v['proved_gt_target'] for v in rec['moid'].values()) else None
print(json.dumps(rec, indent=1))
