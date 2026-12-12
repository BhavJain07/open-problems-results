"""Systematic checks of Table III: Sutherland S used for mu, and the constant
reproducing the k_t column.  Usage: python3 -I ktfit.py merged.csv"""
exec(open('./lean-frontiers/standards-audit/ussa1976/src/_paths.py').read())
import csv, sys, json
from atm76 import props, mp, F, mu_of_T, kt_of_T, BETA
rows = [r for r in csv.DictReader(open(sys.argv[1])) if r['agree'] == 'yes' and r['table'] == 'III']
res = {}
# --- mu with S = 110.4 vs 110 ---
for S in ('110.4', '110', '110.3', '110.5'):
    nb = nt = 0
    for r in rows:
        if r['col'] != 'mu':
            continue
        p = props(Z=int(r['alt'])) if r['kind'] == 'geom' else props(H=int(r['alt']))
        m = mu_of_T(p['T'], S) * F(10) ** 5
        e = float((F(r['printed']) - m) * 10 ** 4)
        if abs(e) > 20:
            continue
        nt += 1; nb += abs(e) > 0.52
    res['mu_S=' + S] = '%d/%d outside 0.5ulp' % (nb, nt)
# --- kt: ratio printed/eq53 (mantissa, x1000 factor ignored) ---
pts = []
for r in rows:
    if r['col'] != 'kt':
        continue
    p = props(Z=int(r['alt'])) if r['kind'] == 'geom' else props(H=int(r['alt']))
    m = p['kt']
    em = int(mp.floor(mp.log10(m)))
    ratio = F(r['printed']) / (m / mp.power(10, em))
    if abs(ratio - 1) > 0.01:
        continue   # OCR misreads
    pts.append((p['T'], ratio, F(r['printed']), r))
rs = sorted(float(x[1]) for x in pts)
res['kt_ratio_printed_over_eq53'] = dict(n=len(rs), min=rs[0], median=rs[len(rs) // 2], max=rs[-1])
# fit c (with A=245.4) : printed = c*T^1.5/(T+245.4*10^(-12/T)) * 10^3 /10^em
def viol(c, A=F('245.4')):
    nb = 0
    for T, _, pr, r in pts:
        m = c * T ** F(1.5) / (T + A * mp.power(10, -12 / T))
        em = int(mp.floor(mp.log10(m)))
        e = float((pr - m / mp.power(10, em)) * 10 ** 4)
        nb += abs(e) > 0.52
    return nb
best = []
for k in range(-30, 31):
    c = F('2.65016e-3') + F(k) * F('1e-8')
    best.append((viol(c), float(c)))
best.sort()
res['kt_best_c_A245.4'] = best[:5]
# Alternative: kt computed from the 1962 kcal formula with factor 4.1858 and T-shift?
# Ratio vs temperature (to see any T dependence)
byT = {}
for T, ratio, _, _ in pts:
    byT.setdefault(round(float(T)), []).append(float(ratio))
res['kt_ratio_by_T'] = {k: round(sum(v) / len(v), 7) for k, v in sorted(byT.items())[::10]}
print(json.dumps(res, indent=1))

# fine scan
fine = []
for k in range(0, 41):
    c = F('2.650184e-3') + F(k) * F('5e-10')
    fine.append((float(c), viol(c)))
print('fine', fine)
c = F('2.650190e-3')
for T, ratio, pr, r in pts:
    m = c * T ** F(1.5) / (T + F('245.4') * mp.power(10, -12 / T))
    em = int(mp.floor(mp.log10(m)))
    e = float((pr - m / mp.power(10, em)) * 10 ** 4)
    if abs(e) > 0.52:
        print('viol', r['page'], r['alt'], r['printed'], e, r['raw'])
print('6.325e-7*4.19 =', 6.325e-7 * 4.19, ' 6.325e-7*4.1858=', 6.325e-7 * 4.1858)
