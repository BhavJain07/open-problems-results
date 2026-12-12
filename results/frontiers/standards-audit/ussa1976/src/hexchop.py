"""Test: geometric pages computed with H(Z) chopped/rounded to IBM-360 single
precision (6 hex digits) vs exact H(Z).  Usage: python3 -I hexchop.py merged.csv"""
exec(open('./lean-frontiers/standards-audit/ussa1976/src/_paths.py').read())
import csv, sys
from atm76 import props, H_of_Z, mp, F
TRUNC = {'P_mb', 'P_torr', 'P_ratio', 'mu_ratio', 'eta_ratio', 'kt_ratio'}
FIX = {'T': 3, 'TM': 3, 'g': 4, 'Hp': 1, 'V': 2, 'Cs': 2}
COLS = ['T', 'TM', 'P_mb', 'P_torr', 'P_ratio', 'rho', 'rho_ratio', 'n', 'L', 'nu', 'Hp', 'V', 'Cs',
        'mu', 'eta', 'mu_ratio', 'eta_ratio', 'kt_ratio']

def hexulp(x):
    e = 0
    while 16 ** e <= abs(x):
        e += 1
    return F(16) ** (e - 6)

def variants(Z):
    H = H_of_Z(Z)
    u = hexulp(H)
    return {'exact': H, 'chop16': mp.floor(H / u) * u, 'round16': mp.nint(H / u) * u}

rows = [r for r in csv.DictReader(open(sys.argv[1]))
        if r['agree'] == 'yes' and r['kind'] == 'geom' and r['col'] in COLS]
cache = {}
res = {}
for r in rows:
    Z = int(r['alt'])
    band = 'Z<66220' if Z < 66220 else 'Z>=66220'
    for name, H in variants(Z).items():
        k = (Z, name)
        if k not in cache:
            cache[k] = props(Z=Z, H=H)
        p = cache[k]; c = r['col']; m = p[c]; pr = F(r['printed'])
        if c in FIX:
            e = float((pr - m) * 10 ** FIX[c])
        else:
            em = int(mp.floor(mp.log10(abs(m))))
            nd = len(r['printed'].split('.')[1])
            e = min((float((pr - m / mp.power(10, eu)) * 10 ** nd) for eu in (em - 1, em, em + 1)), key=abs)
        if abs(e) > 20:
            continue
        ok = (-1.02 <= e <= 0.02) if c in TRUNC else abs(e) <= 0.52
        d = res.setdefault((band, name), [0, 0])
        d[0] += 1; d[1] += (not ok)
for k in sorted(res):
    print(k, 'n=%d viol=%d' % tuple(res[k]))
