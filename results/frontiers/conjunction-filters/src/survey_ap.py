"""Apogee/perigee filter survey over the 7-day sub-5 km conjunction list.

For every object: nominal radius band [q,Q] under four element conventions
(K: TLE Kozai a; B: SGP4 un-Kozai ao, = python-sgp4 altp/alta; M0: SGP4 mean
elements at window start; O0: osculating elements of SGP4 state at window
start).  For every conjunction (SGP4 miss d < 5 km) the 'breaking pad'
  p* = max(q1,q2) - min(Q1,Q2) - D      (D = 5 km)
is the pad below which the filter (with threshold D) rejects the pair.
Writes results/ap_survey.csv with the events that have p* > 0 in any convention.
"""
import sys, math, csv
import numpy as np
from sgp4.api import Satrec, WGS72, jday
import catalog, filters as F

D = 5.0
JD0, FR0 = jday(2026, 12, 12, 0, 0, 0)


def main():
    objs = catalog.load()
    bycat = {}
    for name, l1, l2, g in objs:
        s = Satrec.twoline2rv(l1, l2, WGS72)
        bycat[l1[2:7]] = (name, l1, l2, s)
    bands = {}

    def band(cat):
        if cat in bands:
            return bands[cat]
        name, l1, l2, s = bycat[cat]
        out = {'K': F.apsides_K(s), 'B': F.apsides_B(s)}
        m = F.mean_elements_at(s, JD0, FR0)
        o = F.osc_elements_at(s, JD0, FR0)
        out['M0'] = (m['a'] * (1 - m['e']), m['a'] * (1 + m['e'])) if m else None
        m1 = F.mean_elements_at(s, JD0 + 7, FR0)
        out['Mw'] = (min(m['a'] * (1 - m['e']), m1['a'] * (1 - m1['e'])),
                     max(m['a'] * (1 + m['e']), m1['a'] * (1 + m1['e']))) if (m and m1) else None
        out['O0'] = (o['a'] * (1 - o['e']), o['a'] * (1 + o['e'])) if o else None
        bands[cat] = out
        return out

    rows = []
    n = 0
    stats = {k: [0, 0.0] for k in ('K', 'B', 'M0', 'O0', 'Mw')}
    with open(sys.argv[1]) as f:
        rd = csv.DictReader(f)
        for r in rd:
            n += 1
            c1, c2 = r['cat1'], r['cat2']
            b1, b2 = band(c1), band(c2)
            ps = {}
            for k in stats:
                if b1[k] is None or b2[k] is None:
                    ps[k] = float('nan'); continue
                ps[k] = F.gap(b1[k], b2[k]) - D
                if ps[k] > 0:
                    stats[k][0] += 1
                    stats[k][1] = max(stats[k][1], ps[k])
            if any(ps[k] > 0 for k in ps):
                rows.append((c1, c2, r['tca_s'], r['dmin_km'], ps['K'], ps['B'], ps['M0'], ps['O0'], ps['Mw'],
                             bycat[c1][0], bycat[c2][0]))
    print('events', n)
    for k, (cnt, mx) in stats.items():
        print('convention %-3s rejected-but-conjunct (pad 0): %7d   max breaking pad %.3f km' % (k, cnt, mx))
    for pad in (1, 2, 5, 10, 20, 30):
        print('pad %2d km: ' % pad + '  '.join('%s %d' % (k, sum(1 for r in rows if r[4 + i] > pad))
                                              for i, k in enumerate(('K', 'B', 'M0', 'O0', 'Mw'))))
    with open(sys.argv[2], 'w') as f:
        f.write('cat1,cat2,tca_s,dmin_km,pK,pB,pM0,pO0,pMw,name1,name2\n')
        for r in sorted(rows, key=lambda z: -np.nanmax(z[4:9])):
            f.write('%s,%s,%s,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%s,%s\n' % r)


if __name__ == '__main__':
    main()
