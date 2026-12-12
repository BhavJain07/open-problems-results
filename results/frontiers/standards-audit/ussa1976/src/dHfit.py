"""Per-altitude feasible interval for a shift dH applied to H(Z) on geometric pages.
Usage: python3 -I dHfit.py merged.csv out.csv"""
exec(open('./lean-frontiers/standards-audit/ussa1976/src/_paths.py').read())
import csv, sys
from collections import defaultdict
from atm76 import props, H_of_Z, mp, F, R0
TRUNC = {'P_mb', 'P_torr', 'P_ratio'}
FIX = {'T': 3, 'TM': 3}
COLS = ['T', 'TM', 'P_mb', 'P_torr', 'P_ratio', 'rho', 'rho_ratio', 'n', 'L', 'nu']
rows = [r for r in csv.DictReader(open(sys.argv[1]))
        if r['agree'] == 'yes' and r['kind'] == 'geom' and r['col'] in COLS and int(r['alt']) >= 20000]
byz = defaultdict(list)
for r in rows:
    byz[int(r['alt'])].append(r)
shifts = [F(i) / 1000 for i in range(-250, 101, 2)]
out = []
for Z, rs in sorted(byz.items()):
    H0 = H_of_Z(Z)
    feas = []
    for d in shifts:
        p = props(Z=Z, H=H0 + d)
        nb = 0
        for r in rs:
            c = r['col']; m = p[c]; pr = F(r['printed'])
            if c in FIX:
                e = float((pr - m) * 10 ** FIX[c])
            else:
                em = int(mp.floor(mp.log10(abs(m))))
                nd = len(r['printed'].split('.')[1])
                e = min((float((pr - m / mp.power(10, eu)) * 10 ** nd) for eu in (em - 1, em, em + 1)), key=abs)
            if abs(e) > 20:
                continue
            ok = (-1.02 <= e <= 0.02) if c in TRUNC else abs(e) <= 0.52
            nb += (not ok)
        feas.append((float(d), nb))
    mn = min(nb for _, nb in feas)
    ds = [d for d, nb in feas if nb == mn]
    out.append(dict(Z=Z, n=len(rs), minviol=mn, dlo=min(ds), dhi=max(ds), zero_viol=dict(feas)[0.0]))
w = csv.DictWriter(open(sys.argv[2], 'w', newline=''), fieldnames=list(out[0].keys()))
w.writeheader(); w.writerows(out)
for o in out[::6]:
    print(o)
