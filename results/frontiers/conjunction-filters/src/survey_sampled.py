"""Sampled-envelope apogee/perigee filter: band = [min, max] of the SGP4
radius sampled every STEP minutes over the window (cf. Woodburn et al. 'APS',
Srinivas et al. 2026).  Breaking pad p* = gap - D for each sub-5 km conjunction."""
import sys, csv, math
import numpy as np
from sgp4.api import Satrec, SatrecArray, WGS72, jday
import catalog
D = 5.0
JD0, FR0 = jday(2026, 12, 12, 0, 0, 0)
step = float(sys.argv[1])
objs = catalog.load()
cats, sats = [], []
for name, l1, l2, g in objs:
    s = Satrec.twoline2rv(l1, l2, WGS72)
    if s.method == 'n':
        cats.append(l1[2:7]); sats.append(s)
fr = FR0 + np.arange(0, 7 * 1440 + 1e-9, step) / 1440.0
e, r, v = SatrecArray(sats).sgp4(np.full(len(fr), JD0), fr)
rr = np.linalg.norm(r, axis=2)
rr[e != 0] = np.nan
lo = dict(zip(cats, np.nanmin(rr, 1))); hi = dict(zip(cats, np.nanmax(rr, 1)))
best = []; cnt = {p: 0 for p in (0, 1, 5, 10, 20)}
with open('../results/conj7_5km.csv') as f:
    for row in csv.DictReader(f):
        a, b = row['cat1'], row['cat2']
        p = max(lo[a], lo[b]) - min(hi[a], hi[b]) - D
        for k in cnt:
            if p > k: cnt[k] += 1
        if p > 0: best.append((p, a, b, row['tca_s'], row['dmin_km']))
best.sort(reverse=True)
print('step %g min: events rejected-but-conjunct by pad:' % step, cnt)
for x in best[:5]: print(x)
