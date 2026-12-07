import sys, os, importlib.util
import numpy as np
# my independent numbers (two step sizes for convergence)
spec = importlib.util.spec_from_file_location('indep', os.path.abspath('indep.py')); I = importlib.util.module_from_spec(spec); spec.loader.exec_module(I)
sys.path.insert(0, '../src')
import nh_proof as N
N.NHJET = os.path.abspath('nhjet_audit'); N.CACHE = os.path.abspath('cache_fresh')
from flint import arb
for name, u0 in [('g1', [1.21445265, 0.0]), ('g2', [2.80267256, 0.0])]:
    ua, Xa, Za, Ta, _ = I.newton(u0)
    ub, Xb, Zb, Tb, _ = I.newton(u0, h=0.025, N=30)
    print(name, 'step-size change: |du|=%.1e |dT|=%.1e max|dcoef|=%.1e' % (np.max(abs(ua-ub)), abs(Ta-Tb), max(np.max(abs(Xa-Xb)), np.max(abs(Za-Zb)))))
    ok, K, U, rt = N.krawczyk(u0, 1e-7)
    Ks = [K[i].intersection(U[i]) for i in range(2)]
    T, _ = N.F(Ks, 3)
    bad = []
    inside = lambda b, v: (b.lower() <= arb(v) + arb(2e-13)*(1+abs(v))) and (b.upper() >= arb(v) - arb(2e-13)*(1+abs(v)))
    for i in range(2):
        if not inside(K[i], ua[i]): bad.append(('u', i))
    if not inside(rt, Ta): bad.append('T')
    for m in I.MON[1:]:
        for i, J in enumerate([Xa, Za]):
            if not inside(T[i].coef(m), J[I.IDX[m]]): bad.append((m, i, T[i].coef(m).str(12, radius=True), J[I.IDX[m]]))
    print(name, 'all 18 jet coefficients + fixed point + period of my float computation inside CAPD enclosures:', not bad, bad)
