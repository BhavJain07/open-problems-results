"""Exact (rational) checks of ERG Table 1 and Table 3.

  * m -> ft: is the printed map a function (same metres -> same feet everywhere)?
  * km -> mi: does a single true distance d exist that rounds to the printed km
    AND to the printed mi?  Tested under three rounding models, all exact:
      nearest : |d - k| <= 0.05 and |d/c - m| <= 0.05
      lenient : |d - k| <= 0.1  and |d/c - m| <= 0.1   (any of floor/nearest/ceil)
    with c = 1.609344 km/mi (exact by definition), the "11.0+ (7.0+)" cap treated
    as consistent.  A pair inconsistent under the lenient model cannot come from
    any consistent 0.1-step rounding of one distance.
  * monotonicity: large >= small; night >= day (flag, many may be legitimate).
"""
import sys, re, json, collections
from fractions import Fraction as F
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import load_tsv

W = sys.argv[1]
C = F('1.609344')
FT = F('0.3048')

def num(s):
    s = s.strip().strip('()').replace(' km', '').replace(' mi', '').replace(' m', '').replace(' ft', '').strip()
    plus = s.endswith('+')
    return F(s.rstrip('+')), plus

def pair_ok(k, m, tol):
    """exists d: |d-k|<=tol and |d - m*C| <= tol*C ?  (intervals intersect)"""
    lo1, hi1 = k - tol, k + tol
    lo2, hi2 = (m - tol) * C, (m + tol) * C
    return max(lo1, lo2) <= min(hi1, hi2)

def gap(k, m):
    """distance between printed km and printed mi converted, in km"""
    return k - m * C

findings = collections.defaultdict(list)
mft = collections.defaultdict(collections.Counter)   # m -> ft -> count (with locations)
mft_where = collections.defaultdict(list)

T1 = load_tsv(f'{W}/table1.tsv')
# use one row per band (values are per band)
bands = {}
for r in T1:
    bands.setdefault((r['pdfpage'], r['band']), []).append(r)

for key, rs in bands.items():
    r = rs[0]
    ids = '/'.join(sorted({x['id'] for x in rs}))
    names = ' / '.join(x['name'] for x in rs)
    loc = dict(table=1, page=int(r['page']), ids=ids, names=names)
    for sz in ('s', 'l'):
        if r[f'{sz}_iso_m'] == '':
            continue
        m_, _ = num(r[f'{sz}_iso_m']); f_, _ = num(r[f'{sz}_iso_ft'])
        mft[m_][f_] += 1
        mft_where[(m_, f_)].append(dict(loc, field=f'{sz}_iso'))
        for tod in ('day', 'night'):
            if r[f'{sz}_{tod}_km'] in ('', 'Refer'):
                continue
            k, kp = num(r[f'{sz}_{tod}_km']); mi, mp = num(r[f'{sz}_{tod}_mi'])
            if kp or mp:
                if not (kp and mp and k == 11 and mi == 7):
                    findings['cap_mismatch'].append(dict(loc, field=f'{sz}_{tod}', km=str(k), mi=str(mi)))
                continue
            near, len_ = pair_ok(k, mi, F('0.05')), pair_ok(k, mi, F('0.1'))
            if not near:
                findings['km_mi_nearest_fail' if len_ else 'km_mi_lenient_fail'].append(
                    dict(loc, field=f'{sz}_{tod}', km=str(k), mi=str(mi), mi_of_km=float(k / C), km_of_mi=float(mi * C)))

    # monotonicity
    def v(f):
        s = r[f]
        if s in ('', 'Refer') or s.startswith('to'):
            return None
        return num(s)[0]
    chk = [('l_iso_m', 's_iso_m', 'large<small isolation'),
           ('l_day_km', 's_day_km', 'large<small day PAD'),
           ('l_night_km', 's_night_km', 'large<small night PAD'),
           ('s_night_km', 's_day_km', 'night<day small'),
           ('l_night_km', 'l_day_km', 'night<day large')]
    for big, small, lab in chk:
        a, b = v(big), v(small)
        if a is not None and b is not None and a < b:
            findings['mono'].append(dict(loc, check=lab, big=str(a), small=str(b)))
    # isolation distance vs protective action distance (isolation in m, PAD in km)
    for sz in ('s', 'l'):
        a, d, n = v(f'{sz}_iso_m'), v(f'{sz}_day_km'), v(f'{sz}_night_km')
        if a is not None and d is not None and a / 1000 > d:
            findings['iso_gt_pad'].append(dict(loc, size=sz, iso_m=str(a), day_km=str(d)))

# Table 3
T3 = load_tsv(f'{W}/table3.tsv')
order = collections.OrderedDict()
for r in T3:
    order.setdefault(r['material'], []).append(r)
for r in T3:
    loc = dict(table=3, material=r['material'], container=r['container'])
    m_, f_ = F(r['iso_m']), F(r['iso_ft'])
    mft[m_][f_] += 1
    mft_where[(m_, f_)].append(dict(loc, field='iso'))
    for p in ('dl', 'dm', 'dh', 'nl', 'nm', 'nh'):
        ks, ms = r[f'{p}_km'], r[f'{p}_mi']
        if ks.endswith('+') or ms.endswith('+'):
            if not (ks == '11.0+' and ms == '7.0+'):
                findings['cap_mismatch'].append(dict(loc, field=p, km=ks, mi=ms))
            continue
        k, mi = F(ks), F(ms)
        if not pair_ok(k, mi, F('0.05')):
            findings['km_mi_nearest_fail' if pair_ok(k, mi, F('0.1')) else 'km_mi_lenient_fail'].append(
                dict(loc, field=p, km=ks, mi=ms, mi_of_km=float(k / C), km_of_mi=float(mi * C)))
    # wind monotonicity: low >= moderate >= high ; night >= day
    def val(p):
        s = r[f'{p}_km']
        return F(s.rstrip('+')) + (F(1, 1000) if s.endswith('+') else 0)
    for a, b in (('dl', 'dm'), ('dm', 'dh'), ('nl', 'nm'), ('nm', 'nh'), ('nl', 'dl'), ('nm', 'dm'), ('nh', 'dh')):
        if val(a) < val(b):
            findings['t3_mono'].append(dict(loc, check=f'{a}<{b}', a=r[f'{a}_km'], b=r[f'{b}_km']))
# container monotonicity (rows are listed largest container first)
for mat, rs in order.items():
    for i in range(len(rs) - 1):
        for f in ('iso_m', 'dl_km', 'dm_km', 'dh_km', 'nl_km', 'nm_km', 'nh_km'):
            a, b = F(rs[i][f].rstrip('+')), F(rs[i + 1][f].rstrip('+'))
            if a < b:
                findings['t3_container_mono'].append(dict(material=mat, bigger=rs[i]['container'], smaller=rs[i + 1]['container'], field=f, a=rs[i][f], b=rs[i + 1][f]))

# m->ft map functionality
mft_report = []
for m_, cnt in sorted(mft.items()):
    mft_report.append(dict(m=str(m_), exact_ft=float(m_ / FT), printed={str(k): v for k, v in cnt.items()}))
    if len(cnt) > 1:
        minority = min(cnt, key=lambda k: cnt[k])
        findings['m_ft_nonfunctional'].append(dict(m=str(m_), variants={str(k): v for k, v in cnt.items()},
                                                    minority_where=mft_where[(m_, minority)]))
json.dump(dict(findings=findings, m_ft=mft_report), open(f'{W}/check_tables.json', 'w'), indent=1, default=str)
for k, v in findings.items():
    print(k, len(v))
print('m->ft map:', [(d['m'], round(d['exact_ft']), d['printed']) for d in mft_report])
