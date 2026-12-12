"""All-on-all SGP4 conjunction search (floating point, used only to FIND
candidates; every claim in the paper is re-certified by sgp4_iv.py).

Window: 2026-12-12 00:00 UTC + WINDOW_DAYS days.  Objects: near-Earth
objects of the CelesTrak snapshot.  At steps of DT seconds all positions are
computed with the vectorised SGP4 (sgp4.api.SatrecArray); pairs within
R = DCAND + VMAX*DT/2 are found with a k-d tree; for each such pair the
linearised closest approach inside [t-DT/2, t+DT/2] is computed and pairs with
linearised miss < DCAND are kept and refined by bounded scalar minimisation of
the double-precision SGP4 distance.

Usage: nice -n 15 python screen.py DAYS OUT.csv
"""
import sys, time, math
import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import minimize_scalar
from sgp4.api import Satrec, SatrecArray, WGS72, jday
import catalog

DT = 5.0          # s
DCAND = 10.0      # km, candidate threshold (> 5 km screening threshold)
VMAX = 20.0       # km/s, bound on relative speed used for the search radius
R = DCAND + VMAX * DT / 2.0
JD0, FR0 = jday(2026, 12, 12, 0, 0, 0)


def main(days, out):
    objs = catalog.load()
    sats, keep = [], []
    for k, (name, l1, l2, g) in enumerate(objs):
        s = Satrec.twoline2rv(l1, l2, WGS72)
        if s.error == 0 and 2 * math.pi / s.no_kozai < 225.0 and s.method == 'n':
            sats.append(s)
            keep.append(k)
    print('near-earth objects', len(sats), flush=True)
    arr = SatrecArray(sats)
    nsteps = int(days * 86400 / DT) + 1
    chunk = 120
    events = {}   # (i,j) -> list of (step, dlin, tau)
    t0 = time.time()
    for c0 in range(0, nsteps, chunk):
        steps = np.arange(c0, min(nsteps, c0 + chunk))
        fr = FR0 + steps * DT / 86400.0
        jd = np.full(len(steps), JD0)
        e, r, v = arr.sgp4(jd, fr)
        for kk, st in enumerate(steps):
            P = r[:, kk, :].copy()
            V = v[:, kk, :]
            bad = (e[:, kk] != 0) | ~np.isfinite(P).all(axis=1)
            if bad.any():
                nb = int(bad.sum())
                P[bad] = np.column_stack([1e7 * (1 + np.arange(nb)), np.zeros(nb), np.zeros(nb)])
            tree = cKDTree(P)
            pr = tree.query_pairs(R, output_type='ndarray')
            if len(pr) == 0:
                continue
            i, j = pr[:, 0], pr[:, 1]
            dr = P[j] - P[i]
            dv = V[j] - V[i]
            vv = (dv * dv).sum(1)
            tau = -(dr * dv).sum(1) / np.maximum(vv, 1e-12)
            tau = np.clip(tau, -DT / 2, DT / 2)
            dl = np.linalg.norm(dr + dv * tau[:, None], axis=1)
            m = dl < DCAND
            for a, b, d, ta in zip(i[m], j[m], dl[m], tau[m]):
                events.setdefault((int(a), int(b)), []).append((int(st), float(d), float(ta)))
        if (c0 // chunk) % 100 == 0:
            print('step', c0, '/', nsteps, 'pairs', len(events),
                  'elapsed %.0f s' % (time.time() - t0), flush=True)

    # refine: split each pair's steps into events separated by > 60 s
    rows = []
    for (a, b), lst in events.items():
        lst.sort()
        groups = [[lst[0]]]
        for x in lst[1:]:
            if x[0] - groups[-1][-1][0] > 60.0 / DT:
                groups.append([x])
            else:
                groups[-1].append(x)
        for g in groups:
            st, d, ta = min(g, key=lambda z: z[1])
            tc = st * DT + ta   # seconds from T0
            sa, sb = sats[a], sats[b]

            def dist(ts):
                f = FR0 + ts / 86400.0
                e1, r1, v1 = sa.sgp4(JD0, f)
                e2, r2, v2 = sb.sgp4(JD0, f)
                if e1 or e2:
                    return 1e9
                return math.dist(r1, r2)
            res = minimize_scalar(dist, bounds=(tc - DT, tc + DT), method='bounded',
                                  options={'xatol': 1e-4})
            span = (g[-1][0] - g[0][0]) * DT
            rows.append((objs[keep[a]][1][2:7], objs[keep[b]][1][2:7], res.x, res.fun,
                         len(g), span))
    rows.sort(key=lambda z: z[3])
    with open(out, 'w') as f:
        f.write('cat1,cat2,tca_s,dmin_km,nsteps,span_s\n')
        for row in rows:
            f.write('%s,%s,%.4f,%.6f,%d,%.0f\n' % row)
    print('done', len(rows), 'events', 'elapsed %.0f s' % (time.time() - t0))


if __name__ == '__main__':
    main(float(sys.argv[1]), sys.argv[2])
