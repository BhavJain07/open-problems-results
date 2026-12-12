"""Test whether geometric-altitude pages were computed with a slightly low H(Z).

For agreed OCR cells on geometric pages, recompute the model with
H' = H(Z) * (1 - kappa) and count entries outside the printing tolerance
(rounded columns: |err| <= 0.5 ulp; truncated columns: -1 <= err <= 0).
Usage: python3 -I geomshift.py merged.csv
"""
exec(open('./lean-frontiers/standards-audit/ussa1976/src/_paths.py').read())
import csv
import sys
from atm76 import props, H_of_Z, mp, F

TRUNC = {'P_mb', 'P_torr', 'P_ratio', 'mu_ratio', 'eta_ratio', 'kt_ratio'}
FIX = {'T': 3, 'TM': 3, 'g': 4, 'Hp': 1, 'V': 2, 'Cs': 2}
COLS = ['T', 'TM', 'P_mb', 'P_torr', 'P_ratio', 'rho', 'rho_ratio', 'n', 'nu', 'L', 'Hp', 'V',
        'Cs', 'mu', 'eta', 'mu_ratio', 'eta_ratio', 'kt_ratio']

rows = [r for r in csv.DictReader(open(sys.argv[1]))
        if r['agree'] == 'yes' and r['kind'] == 'geom' and r['col'] in COLS]
cache = {}


def errs(r, kappa):
    Z = int(r['alt'])
    k = (Z, kappa)
    if k not in cache:
        H = H_of_Z(Z) * (1 - F(kappa))
        cache[k] = props(Z=Z, H=H)
    p = cache[k]
    c = r['col']
    m = p[c]
    pr = F(r['printed'])
    if c in FIX:
        return float((pr - m) * 10 ** FIX[c])
    em = int(mp.floor(mp.log10(abs(m))))
    nd = len(r['printed'].split('.')[1])
    best = None
    for eu in (em - 1, em, em + 1):
        e = float((pr - m / mp.power(10, eu)) * 10 ** nd)
        if best is None or abs(e + (0.5 if c in TRUNC else 0)) < abs(best + (0.5 if c in TRUNC else 0)):
            best = e
    return best


def bad(c, e):
    if abs(e) > 20:      # gross OCR misreads are not informative here
        return None
    if c in TRUNC:
        return not (-1.02 <= e <= 0.02)
    return abs(e) > 0.52


for zmin, zmax in ((0, 30000), (30000, 60000), (60000, 86001)):
    sub = [r for r in rows if zmin <= int(r['alt']) < zmax]
    line = []
    for kappa in ('0', '2.5e-7', '5e-7', '7.5e-7', '1e-6', '1.25e-6', '1.5e-6', '2e-6'):
        nb = nt = 0
        for r in sub:
            b = bad(r['col'], errs(r, kappa))
            if b is None:
                continue
            nt += 1
            nb += b
        line.append('%s:%d/%d' % (kappa, nb, nt))
    print('Z in [%d,%d):' % (zmin, zmax), ' '.join(line))
