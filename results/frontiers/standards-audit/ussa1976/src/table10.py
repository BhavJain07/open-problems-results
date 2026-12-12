"""Check Table 2 (constants), Table 10 (sea-level values) and Table 11
(metric->English factors) of USSA-1976 against the text/equations.
Printed values transcribed by hand from crops in data/crops/.
"""
exec(open('./lean-frontiers/standards-audit/ussa1976/src/_paths.py').read())
import json
from atm76 import mp, F, props, RSTAR, NA, k_B, T0, P0, M0, SIGMA, KT0

p = props(Z=0)
res = {}

# ---- Table 10 ----
T10 = {  # symbol: (printed, model)
    'Cs0': ('3.40294e2', p['Cs']), 'g0': ('9.80665', p['g']), 'Hp0': ('8.4345e3', p['Hp']),
    'kt0': ('2.5326e-3', p['kt']), 'L0': ('6.6328e-8', p['L']),
    'vm0': ('2.3643e1', RSTAR * T0 / P0), 'M0': ('2.89644e1', M0), 'N0': ('2.5470e25', p['n']),
    'P0': ('1.01325e5', P0), 'T0': ('2.8815e2', T0), 'V0': ('4.5894e2', p['V']),
    'eta0': ('1.4607e-5', p['eta']), 'mu0': ('1.7894e-5', p['mu']), 'nu0': ('6.9193e9', p['nu']),
    'rho0': ('1.2250', p['rho'])}
t10 = {}
for k, (pr, m) in T10.items():
    v = F(pr)
    mant = pr.split('e')[0]
    nd = len(mant.split('.')[1]) if '.' in mant else 0
    e = int(pr.split('e')[1]) if 'e' in pr else 0
    ulp = mp.power(10, e - nd)
    t10[k] = dict(printed=pr, model=mp.nstr(m, 10), ratio=mp.nstr(v / m, 10),
                  err_ulp=float((v - m) / ulp))
res['table10'] = t10
# what sigma reproduces Table 10's L0 and nu0
res['sigma_for_table10_L0'] = mp.nstr(SIGMA * mp.sqrt(p['L'] / F('6.6328e-8')), 8)
res['sigma_for_table10_nu0'] = mp.nstr(SIGMA * mp.sqrt(F('6.9193e9') / p['nu']), 8)
# L0 with the Boltzmann form kT/(sqrt2 pi sigma^2 P)
res['L0_using_k'] = mp.nstr(k_B * T0 / (mp.sqrt(2) * mp.pi * SIGMA ** 2 * P0), 8)

# ---- Table 2 consistency ----
res['table2'] = {
    'Rstar_printed': '8.31432e-3 N m/(kmol K)', 'Rstar_text_p3': '8.31432e3',
    'k_vs_Rstar_over_NA': mp.nstr(RSTAR / NA, 10),
    'k_printed': '1.380622e-23',
    'r0_printed': '6.356766e6 km', 'r0_text': '6356.766 km (p.4), 6,356,766 m (p.8)',
    'S_printed': '110 K (also text p.4)', 'S_eq51_text': '110.4 K',
    'beta_text_p4': '1.458 x 10^6 (sign of exponent missing); Table 2 and p.18: 1.458e-6',
    'sigma_printed': '3.65e-1 m', 'sigma_text': '3.65e-10 m (p.4, p.17)'}

# ---- Table 11 conversion factors ("divide by") ----
ft = F('0.3048')
lb = F('0.45359237')
btu_th = F('1054.3502644')       # thermochemical BTU (4.184 J/cal * 251.9957963 cal)
btu_it = F('1055.05585262')
inHg32 = F('3386.389')            # Pa
T11 = {
    'Cs': ('3.048e-1', ft), 'g': ('3.048e-1', ft), 'Hp': ('3.048e-1', ft), 'L': ('3.048e-1', ft),
    'V': ('3.048e-1', ft),
    'kt': ('6.226477504e-3', btu_th / (ft * F(5) / 9)),
    'vm': ('6.242796057e-2', ft ** 3 / lb),
    'M': ('1.000', F(1)),
    'N': ('3.531466672e2', 1 / ft ** 3),
    'P': ('3.386389e1', inHg32 / 100),
    'T': ('5/9', F(5) / 9),
    'eta': ('9.290304e-2', ft ** 2),
    'mu': ('1.488163944', lb / ft),
    'nu': ('1.000', F(1)),
    'rho': ('1.6018463e1', lb / ft ** 3)}
t11 = {}
for k, (pr, m) in T11.items():
    v = F(5) / 9 if pr == '5/9' else F(pr)
    t11[k] = dict(printed=pr, correct=mp.nstr(m, 12), ratio=mp.nstr(v / m, 10))
t11['kt']['correct_IT_BTU'] = mp.nstr(btu_it / (ft * F(5) / 9), 12)
res['table11'] = t11

# ---- eq (53) at sea level ----
res['eq53_sea_level'] = mp.nstr(KT0, 10)
res['eq53_1962_form_x_4.1858e3'] = mp.nstr(F('6.325e-7') * F('4.1858e3') * KT0 / F('2.64638e-3'), 10)
print(json.dumps(res, indent=1))
