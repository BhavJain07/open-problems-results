import sys, math, random, time
import catalog
from sgp4.api import Satrec, WGS72
import sgp4_iv as S
objs = catalog.load()
random.seed(1)
picked = random.sample(objs, 60)
worst = 0; n = 0; t0 = time.time(); nw = 0
for name, l1, l2, g in picked:
    s = Satrec.twoline2rv(l1, l2, WGS72)
    if s.method != 'n': continue
    try:
        si = S.SatIV(l1, l2)
    except ValueError as e:
        print('skip', l1[2:7], e); continue
    for t in [0.0, 37.5, 1440.0, 5000.0, 10000.0]:
        e, r, v = s.sgp4_tsince(t)
        if e: continue
        try:
            p, mrt = si.position(t)
        except ValueError as ex:
            print('iv err', l1[2:7], t, ex, 'cpp err', e); continue
        d = math.sqrt(sum((float(pi.mid) - ri) ** 2 for pi, ri in zip(p, r)))
        w = max(float(pi.delta) for pi in p)
        worst = max(worst, d); nw = max(nw, w); n += 1
print('evals', n, 'max |iv-cpp| km', worst, 'max width', nw, 'time', time.time() - t0)
