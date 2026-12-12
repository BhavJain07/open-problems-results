"""IBRD CAR 136 (Jamaica, 2024-2027): exact replay of the Named Storm trigger.

Sources (all public):
  * Prospectus Supplement / HKEX listing document ft2024-XS2806459314.pdf: payout formula PT-12/13,
    Calculated Central Pressure PT-15/16, Figure 1 (sub-areas) and Figure 2 (Min CP1/Min CP2) on II-2/II-3,
    Table 3 (sample simulated payouts) on II-4/II-5.
  * NHC ATCF B-deck (final best track) bal022024.dat / bal132025.dat; ATCF A-deck CARQ tau-0 lines
    (real-time operational analyses) aal022024.dat / aal132025.dat; HURDAT2 hurdat2-1851-2025-092326.txt.

The sub-area coordinates live in the confidential "AIR Data File"; we use coordinates DIGITISED from
Figure 2 (graticule-calibrated, Mercator; estimated digitisation error <= 0.01 deg).  Thresholds are
printed in Figure 2 and are cross-checked exactly against Table 3 below.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from geom import P, Q, orient, on_boundary, inside_closed, edges, segments_intersect

LAT = {k: Q(v) for k, v in dict(a='18.90', b='18.65', c='18.15', d='17.65', e='17.15').items()}
LON = [Q(v) for v in ('-78.65', '-78.15', '-77.65', '-77.15', '-76.65', '-76.15', '-75.65')]


def rect(s, n, w, e):
    return [(s, w), (n, w), (n, e), (s, e)]


a, b, c, d, e = (LAT[k] for k in 'abcde')
L0, L1, L2, L3, L4, L5, L6 = LON
SUB = {
    1: [(b, L0), (a, L1), (b, L1)],
    2: rect(b, a, L1, L2),
    3: [(b, L2), (a, L2), (b, L3)],
    4: rect(c, b, L0, L1), 5: rect(c, b, L1, L2), 6: rect(c, b, L2, L3), 7: rect(c, b, L3, L4), 8: rect(c, b, L4, L5),
    9: [(b, L5), (c, L6), (c, L5)],
    10: [(c, L0), (c, L1), (d, L1)],
    11: rect(d, c, L1, L2), 12: rect(d, c, L2, L3), 13: rect(d, c, L3, L4), 14: rect(d, c, L4, L5),
    15: [(c, L5), (c, L6), (d, L5)],
    16: [(d, L1), (d, L2), (e, L2)],
    17: rect(e, d, L2, L3), 18: rect(e, d, L3, L4),
    19: [(d, L4), (d, L5), (e, L4)],
}
CP1 = {1: 920, 2: 920, 3: 920, 4: 932, 5: 958, 6: 945, 7: 947, 8: 932, 9: 920, 10: 920, 11: 940, 12: 960,
       13: 969, 14: 940, 15: 920, 16: 920, 17: 926, 18: 950, 19: 920}
CP2 = {k: 900 for k in CP1}
# Covered Area outline (Figure 1, left panel), same digitisation.
COVERED = [(b, L0), (a, L1), (a, L2), (b, L3), (b, L5), (c, L6), (e, L4), (e, L2), (c, L0)]

# Table 3 (II-5): (simulation year, event, [(sub-area, CCP mb, payout % as printed)], event payout %)
TABLE3 = [
    (1, 1, [(15, 902, 93), (9, 906, 79)], 100), (2, 1, [(18, 925, 65), (13, 930, 70)], 100),
    (3, 1, [(7, 944, 34), (6, 945, 30), (5, 948, 42)], 100), (4, 1, [(18, 937, 48), (13, 937, 62)], 100),
    (5, 1, [(17, 907, 81), (16, 907, 76)], 100), (6, 1, [(10, 882, 100)], 100), (7, 1, [(13, 957, 42)], 42),
    (7, 2, [(12, 956, 35), (5, 956, 32)], 58), (8, 1, [(4, 903, 93)], 93), (9, 1, [(18, 944, 38), (12, 944, 49)], 87),
    (10, 1, [(7, 947, 30), (5, 952, 37)], 67), (11, 1, [(18, 936, 50)], 50), (12, 1, [(11, 935, 39)], 39),
    (13, 1, [(13, 963, 36)], 36), (14, 1, [(13, 968, 31)], 31), (15, 1, [(7, 947, 30)], 30),
]


def pct(k, ccp):
    """Payout percentage (exact rational, in %) for sub-area k at Calculated Central Pressure ccp."""
    ccp = Q(ccp)
    if ccp > CP1[k]:
        return F(0)
    if ccp > CP2[k]:
        return 30 + F(70) * (CP1[k] - ccp) / (CP1[k] - CP2[k])
    return F(100)


def round_half_up(x):
    return math.floor(x + F(1, 2))


def check_table3():
    rows = []
    ok = True
    for yr, ev, parts, tot in TABLE3:
        exact = [pct(k, ccp) for k, ccp, _ in parts]
        r = [round_half_up(x) for x in exact]
        good = all(ri == shown for ri, (_, _, shown) in zip(r, parts))
        ok &= good
        rows.append(dict(year=yr, event=ev, parts=[(k, ccp, shown, str(x)) for (k, ccp, shown), x in zip(parts, exact)],
                         match=good))
    return ok, rows


# ---------------------------------------------------------------- track handling
def parse_deck(path, tech):
    """ATCF deck -> list of (time 'YYYYMMDDHHMM', lat, lon, pmin) for technique tech at tau 0 (34-kt lines)."""
    out = {}
    for line in open(path):
        f = [x.strip() for x in line.split(',')]
        if len(f) < 12 or f[4] != tech or f[5] != '0':
            continue
        t = f[2] + (f[3].zfill(2) if tech == 'BEST' and f[3] else '00')
        if tech == 'CARQ':
            t = f[2] + '00'
        la = Q(f[6][:-1]) / 10 * (1 if f[6][-1] == 'N' else -1)
        lo = Q(f[7][:-1]) / 10 * (-1 if f[7][-1] == 'W' else 1)
        out[t] = (t, la, lo, int(f[9]))
    return [out[k] for k in sorted(out)]


def crossings(poly, p, q):
    """Parameters t in [0,1] where segment p->q meets the polygon boundary (exact)."""
    ts = set()
    for u, v in edges(poly):
        # solve p + t (q-p) = u + s (v-u)
        d1 = (q[1] - p[1], q[0] - p[0])
        d2 = (v[1] - u[1], v[0] - u[0])
        den = d1[0] * d2[1] - d1[1] * d2[0]
        wx, wy = u[1] - p[1], u[0] - p[0]
        if den == 0:
            # parallel: collinear overlap endpoints
            if orient(p, q, u) == 0:
                for w in (u, v):
                    L = d1[0] ** 2 + d1[1] ** 2
                    t = ((w[1] - p[1]) * d1[0] + (w[0] - p[0]) * d1[1]) / L
                    if 0 <= t <= 1:
                        ts.add(t)
            continue
        t = (wx * d2[1] - wy * d2[0]) / den
        s = (wx * d1[1] - wy * d1[0]) / den
        if 0 <= t <= 1 and 0 <= s <= 1:
            ts.add(t)
    return sorted(ts)


def ccp_all(track, dlat=F(0), dlon=F(0), dp=F(0)):
    """Calculated Central Pressure per sub-area (exact; linear-in-parameter interpolation)."""
    pts = [(la + dlat, lo + dlon, F(pm) - dp) for _, la, lo, pm in track]
    res = {}
    for k, poly in SUB.items():
        cands = []
        for la, lo, pm in pts:
            if inside_closed(poly, (la, lo)):
                cands.append(pm)
        for (la1, lo1, p1), (la2, lo2, p2) in zip(pts, pts[1:]):
            for t in crossings(poly, (la1, lo1), (la2, lo2)):
                cands.append(p1 + t * (p2 - p1))
        if cands:
            res[k] = min(cands)
    return res


def payout(ccps):
    s = sum((pct(k, v) for k, v in ccps.items()), F(0))
    return min(F(100), s)


def hav_km(la1, lo1, la2, lo2, R=6378.1):
    la1, lo1, la2, lo2 = map(math.radians, (la1, lo1, la2, lo2))
    a = math.sin((la1 - la2) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo1 - lo2) / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))


def ccp_haversine_variant(track):
    """Same, but pressure interpolated by the contract's haversine Distance fraction (float)."""
    pts = [(float(la), float(lo), pm) for _, la, lo, pm in track]
    res = {}
    for k, poly in SUB.items():
        cands = []
        for (_, la, lo, pm) in track:
            if inside_closed(poly, (la, lo)):
                cands.append(float(pm))
        for (_, a1, o1, p1), (_, a2, o2, p2) in zip(track, track[1:]):
            for t in crossings(poly, (a1, o1), (a2, o2)):
                xla, xlo = float(a1 + t * (a2 - a1)), float(o1 + t * (o2 - o1))
                Dt = hav_km(float(a1), float(o1), float(a2), float(o2))
                frac = hav_km(float(a1), float(o1), xla, xlo) / Dt if Dt else 0
                cands.append(p1 + frac * (p2 - p1))
        if cands:
            res[k] = min(cands)
    return res


def min_shift(track, dir_lat, dir_lon, step=F(1, 1000), smax=F(1)):
    """Smallest s = j*step (deg, along unit-ish direction) at which payout > 0."""
    j = 0
    while j * step <= smax:
        s = j * step
        if payout(ccp_all(track, dlat=s * dir_lat, dlon=s * dir_lon)) > 0:
            return s
        j += 1
    return None


def main():
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'raw')
    out = {}
    # 1. Geometry sanity of the reconstruction: sub-areas tile the Covered Area.
    from geom import shoelace2, self_intersections
    area_sub = sum(abs(shoelace2(p)) / 2 for p in SUB.values())
    area_cov = abs(shoelace2(COVERED)) / 2
    out['tiling'] = dict(sum_subareas=str(area_sub), covered=str(area_cov),
                         simple=all(self_intersections(p) == [] for p in SUB.values()))
    print('sub-area areas sum', area_sub, 'covered area', area_cov)
    ok, rows = check_table3()
    out['table3_consistent'] = ok
    out['table3'] = rows
    print('Table 3 reproduced exactly from Figure-2 thresholds (half-up rounding):', ok)
    for r in rows:
        if not r['match']:
            print('  mismatch', r)
    storms = {
        'Beryl2024': ('bal022024.dat', 'aal022024.dat', ('202407021200', '202407041800')),
        'Melissa2025': ('bal132025.dat', 'aal132025.dat', ('202510260000', '202510300000')),
    }
    for name, (bdeck, adeck, (t0, t1)) in storms.items():
        tracks = {
            'final_best_track': [x for x in parse_deck(os.path.join(base, bdeck), 'BEST') if t0 <= x[0] <= t1],
            'operational_CARQ': [x for x in parse_deck(os.path.join(base, adeck), 'CARQ') if t0 <= x[0] <= t1],
        }
        out[name] = {}
        for tv, tr in tracks.items():
            cc = ccp_all(tr)
            po = payout(cc)
            hv = ccp_haversine_variant(tr)
            margins = {k: str(v - CP1[k]) for k, v in cc.items()}
            r = dict(ccp={k: str(v) for k, v in cc.items()}, ccp_float={k: float(v) for k, v in cc.items()},
                     ccp_haversine={k: v for k, v in hv.items()},
                     pct={k: str(pct(k, v)) for k, v in cc.items()}, payout=str(po), payout_float=float(po),
                     margin_to_CP1=margins,
                     track=[(t, str(la), str(lo), pm) for t, la, lo, pm in tr])
            if po == 0:
                r['pressure_drop_needed'] = str(min(v - CP1[k] for k, v in cc.items()))
                r['min_north_shift_deg'] = str(min_shift(tr, F(1), F(0)))
                # 2-D: 24 directions, shift measured in km
                dirs = {}
                for ang in range(0, 360, 15):
                    th = math.radians(ang)
                    dla = F(round(math.cos(th) * 1000), 1000)
                    dlo = F(round(math.sin(th) / math.cos(math.radians(17.5)) * 1000), 1000)
                    s = min_shift(tr, dla, dlo, step=F(1, 200), smax=F(2))
                    dirs[ang] = None if s is None else float(s) * 111.2
                r['min_shift_km_by_bearing'] = dirs
            else:
                # pressure rise that would bring the payout below 100% / to 0
                lo_, hi_ = F(0), F(80)
                for _ in range(40):
                    mid = (lo_ + hi_) / 2
                    if payout(ccp_all(tr, dp=-mid)) >= 100:
                        lo_ = mid
                    else:
                        hi_ = mid
                r['pressure_rise_to_drop_below_100'] = float(hi_)
            out[name][tv] = r
            print(f'{name} {tv}: CCP', {k: float(v) for k, v in cc.items()}, 'payout', float(po))
            print('   haversine-interpolation variant:', {k: round(v, 4) for k, v in hv.items()})
            for kk in ('pressure_drop_needed', 'min_north_shift_deg', 'min_shift_km_by_bearing',
                       'pressure_rise_to_drop_below_100'):
                if kk in r:
                    print('  ', kk, r[kk])
    os.makedirs('results', exist_ok=True)
    json.dump(out, open('results/jamaica.json', 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
