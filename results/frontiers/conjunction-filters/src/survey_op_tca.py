"""For orbit-path counterexample candidates (pM3 > 5 km), the MOID of the
SGP4 mean-element ellipses AT the time of closest approach (most favourable
single snapshot).  Breaking pad pT = MOID_T - D."""
import csv, sys
from sgp4.api import Satrec, WGS72, jday
import catalog, filters as F
D = 5.0
JD0, FR0 = jday(2026, 12, 12, 0, 0, 0)
by = {l1[2:7]: (n, l1, l2) for n, l1, l2, g in catalog.load()}
rows = [r for r in csv.DictReader(open('../results/op_survey.csv')) if float(r['pM3']) > 5]
out = []
for r in rows:
    s1 = Satrec.twoline2rv(by[r['cat1']][1], by[r['cat1']][2], WGS72)
    s2 = Satrec.twoline2rv(by[r['cat2']][1], by[r['cat2']][2], WGS72)
    t = float(r['tca_s']) / 86400.0
    m1 = F.mean_elements_at(s1, JD0, FR0 + t); m2 = F.mean_elements_at(s2, JD0, FR0 + t)
    mo = F.moid(m1, m2, ngrid=120, nseed=4)[0]
    out.append((mo - D, r))
out.sort(key=lambda z: -z[0])
for p in (0, 5, 10, 20, 30):
    print('pad %d: %d pairs' % (p, sum(1 for z in out if z[0] > p)))
with open('../results/op_tca.csv', 'w') as f:
    f.write('pT,cat1,cat2,tca_s,dmin_km,pM3,name1,name2\n')
    for p, r in out:
        f.write('%.4f,%s,%s,%s,%s,%s,%s,%s\n' % (p, r['cat1'], r['cat2'], r['tca_s'], r['dmin_km'], r['pM3'], r['name1'], r['name2']))
