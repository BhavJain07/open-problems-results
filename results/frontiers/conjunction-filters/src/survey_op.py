"""Orbit-path (geometric) filter survey.

Idealised filter (the strongest Kepler-sound orbit-path test): reject a pair
when the minimum distance between the two Kepler ellipses (MOID) exceeds
D + pad.  Conventions:
  K   : TLE mean elements (a from Kozai n)                       [epoch]
  M3  : SGP4 mean elements at window start, middle and end; the pair is
        rejected only if all three MOIDs exceed D + pad (Woodburn et al. 2009
        'OP' configuration).
Step 1 (vectorised): an upper bound on MOID, the radial gap at the two
mutual nodes, preselects pairs; step 2: float MOID (grid + Nelder-Mead) on the
preselected pairs.  Output: results/op_survey.csv
"""
import sys, csv, math
import numpy as np
from sgp4.api import Satrec, WGS72, jday
import catalog, filters as F

D = 5.0
PADMIN = 0.0
JD0, FR0 = jday(2026, 12, 12, 0, 0, 0)


def elarr(els):
    return {k: np.array([e[k] for e in els]) for k in ('a', 'e', 'i', 'node', 'argp')}


def node_gap_ub(E1, E2):
    """Vectorised: min over the two mutual nodes of |r1 - r2| (>= MOID)."""
    def h(E):
        return np.stack([np.sin(E['i']) * np.sin(E['node']), -np.sin(E['i']) * np.cos(E['node']),
                         np.cos(E['i'])], -1)
    h1, h2 = h(E1), h(E2)
    nvec = np.cross(h1, h2)
    nn = np.linalg.norm(nvec, axis=1)
    nvec = nvec / np.maximum(nn, 1e-15)[:, None]
    out = np.full(len(nn), np.inf)
    for sgn in (1.0, -1.0):
        d = sgn * nvec
        rs = []
        for E in (E1, E2):
            cO, sO = np.cos(E['node']), np.sin(E['node'])
            cw, sw = np.cos(E['argp']), np.sin(E['argp'])
            ci, si = np.cos(E['i']), np.sin(E['i'])
            P = np.stack([cO * cw - sO * sw * ci, sO * cw + cO * sw * ci, sw * si], -1)
            Q = np.stack([-cO * sw - sO * cw * ci, -sO * sw + cO * cw * ci, cw * si], -1)
            f = np.arctan2((d * Q).sum(1), (d * P).sum(1))
            p = E['a'] * (1 - E['e'] ** 2)
            rs.append(p / (1 + E['e'] * np.cos(f)))
        out = np.minimum(out, np.abs(rs[0] - rs[1]))
    out[nn < 1e-3] = 0.0      # near-coplanar: never preselected (filter passes them)
    return out


def main(inp, out):
    objs = catalog.load()
    bycat = {l1[2:7]: (name, l1, l2) for name, l1, l2, g in objs}
    pairs = {}
    with open(inp) as f:
        for r in csv.DictReader(f):
            key = (r['cat1'], r['cat2'])
            d = float(r['dmin_km'])
            if key not in pairs or d < pairs[key][0]:
                pairs[key] = (d, float(r['tca_s']))
    keys = list(pairs)
    print('unique pairs', len(keys), flush=True)
    cats = sorted({c for k in keys for c in k})
    sat = {c: Satrec.twoline2rv(bycat[c][1], bycat[c][2], WGS72) for c in cats}
    conv = {}
    conv['K'] = {c: F.kep_K(sat[c]) for c in cats}
    for tag, dd in (('M_s', 0.0), ('M_m', 3.5), ('M_e', 7.0)):
        conv[tag] = {c: F.mean_elements_at(sat[c], JD0 + dd, FR0) for c in cats}
    ok = [k for k in keys if all(conv[t][k[0]] and conv[t][k[1]] for t in conv)]
    ub = {}
    for t in conv:
        E1 = elarr([conv[t][k[0]] for k in ok])
        E2 = elarr([conv[t][k[1]] for k in ok])
        ub[t] = node_gap_ub(E1, E2)
    selK = ub['K'] > D + PADMIN
    selM = np.minimum(np.minimum(ub['M_s'], ub['M_m']), ub['M_e']) > D + PADMIN
    print('preselected K', selK.sum(), 'M3', selM.sum(), flush=True)
    rows = []
    selidx = np.nonzero(selK | selM)[0]
    for cnt, idx in enumerate(selidx):
        k = ok[idx]
        res = {t: float('nan') for t in conv}
        if selK[idx]:
            res['K'] = F.moid(conv['K'][k[0]], conv['K'][k[1]], ngrid=120, nseed=4)[0]
        if selM[idx]:
            for t in ('M_s', 'M_m', 'M_e'):
                res[t] = F.moid(conv[t][k[0]], conv[t][k[1]], ngrid=120, nseed=4)[0]
                if res[t] <= D:
                    break
        pK = res['K'] - D if selK[idx] else -1.0
        pM = (min(res['M_s'], res['M_m'], res['M_e']) - D) if (selM[idx] and not np.isnan(res['M_e'])) else -1.0
        if pK > 0 or pM > 0:
            rows.append((k[0], k[1], pairs[k][1], pairs[k][0], pK, pM, res['M_s'], res['M_m'], res['M_e'],
                         bycat[k[0]][0], bycat[k[1]][0]))
        if cnt % 5000 == 0:
            print('moid', cnt, '/', len(selidx), flush=True)
    rows.sort(key=lambda z: -max(z[4], z[5]))
    for pad in (0, 5, 10, 20, 30, 50):
        print('pad %2d: K %d  M3 %d' % (pad, sum(r[4] > pad for r in rows), sum(r[5] > pad for r in rows)))
    with open(out, 'w') as f:
        f.write('cat1,cat2,tca_s,dmin_km,pK,pM3,moid_s,moid_m,moid_e,name1,name2\n')
        for r in rows:
            f.write('%s,%s,%.4f,%.6f,%.4f,%.4f,%.4f,%.4f,%.4f,%s,%s\n' % r)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
