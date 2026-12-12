"""Exact (rational) recomputation for the FuelEU audit. Standard library only.

Every number is a Fraction built from decimal strings, so all comparisons are exact.
Output: work/exact_results.txt (also echoed to stdout).
"""
from fractions import Fraction as F
import sys

out = []
def p(*a):
    s = ' '.join(str(x) for x in a); out.append(s); print(s)
def d(x, n=5):
    return f'{float(x):.{n}f}'

# ---------------------------------------------------------------- 1. stoichiometry
# IUPAC conventional/abridged standard atomic weights (CIAAW 2021, abridged to 4-5 s.f.)
IUPAC = dict(C=F('12.011'), H=F('1.008'), O=F('15.999'), N=F('14.007'))
INTEGER = dict(C=F(12), H=F(1), O=F(16), N=F(14))
# CIAAW intervals (for H and C): H [1.00784, 1.00811], C [12.0096, 12.0116]
H_INT = (F('1.00784'), F('1.00811')); C_INT = (F('12.0096'), F('12.0116'))

def molar(formula, aw):
    return sum(aw[e] * n for e, n in formula.items())
def cf_co2(formula, aw):
    """g CO2 per g compound for complete oxidation: nC * M(CO2) / M(compound)."""
    co2 = aw['C'] + 2 * aw['O']
    return formula.get('C', 0) * co2 / molar(formula, aw)

ROWS = [  # (table label, formula, table Cf value as printed, rows that use it)
    ('methane (bio-LNG, e-LNG rows; LNG)', dict(C=1, H=4), F('2.750')),
    ('methanol (fossil, bio-, e-methanol)', dict(C=1, H=4, O=1), F('1.375')),
    ('ethanol (biofuel row)', dict(C=2, H=6, O=1), F('1.913')),
    ('propane (LPG row)', dict(C=3, H=8), F('3.000')),
    ('n-/iso-butane (LPG row)', dict(C=4, H=10), F('3.030')),
    ('ethane (COM(2026)620 proposed row)', dict(C=2, H=6), F('2.927')),
    ('hydrogen', dict(H=2), F('0')),
    ('ammonia', dict(N=1, H=3), F('0')),
]
HALF_ULP = F('0.0005')  # values are printed to 3 decimals
p('=== 1. Cf_CO2 [gCO2/gfuel]: table vs stoichiometry (exact rationals)')
p(f'{"compound":40s} {"table":>7s} {"IUPAC":>9s} {"integer":>9s}  |table-IUPAC|>0.0005?  |table-int|>0.0005?')
for lab, fm, tv in ROWS:
    a, b = cf_co2(fm, IUPAC), cf_co2(fm, INTEGER)
    p(f'{lab:40s} {d(tv,3):>7s} {d(a):>9s} {d(b):>9s}  {str(abs(tv-a) > HALF_ULP):>8s} ({d(tv-a,4)})   {str(abs(tv-b) > HALF_ULP):>6s} ({d(tv-b,4)})')

# exact witnesses used in Lean
p('exact: Cf(CH3OH, IUPAC) =', cf_co2(dict(C=1, H=4, O=1), IUPAC), '; 44/32 =', F(44, 32))
p('exact: Cf(C3H8, IUPAC) =', cf_co2(dict(C=3, H=8), IUPAC), '; Cf(C4H10, IUPAC) =', cf_co2(dict(C=4, H=10), IUPAC))

# ---------------------------------------------------------------- 2. propane/butane pair, convention-free
# With r = H/C mass ratio and q = 1 + 2 O/C (so CO2/C = q), propane Cf = 3q/(3+8r), butane = 4q/(4+10r).
# Rounding intervals [2.9995, 3.0005] and [3.0295, 3.0305]. Eliminate q exactly:
#   q <= 3.0005(3+8r)/3 and q >= 3.0295(4+10r)/4  =>  r >= r_lo
#   q >= 2.9995(3+8r)/3 and q <= 3.0305(4+10r)/4  =>  r <= r_hi
a1, a2 = F('3.0005') / 3, F('3.0295') / 4   # q <= a1(3+8r), q >= a2(4+10r)
r_lo = (4 * a2 - 3 * a1) / (8 * a1 - 10 * a2)
b1, b2 = F('2.9995') / 3, F('3.0305') / 4   # q >= b1(3+8r), q <= b2(4+10r)
r_hi = (4 * b2 - 3 * b1) / (8 * b1 - 10 * b2)
r_true_lo, r_true_hi = H_INT[0] / C_INT[1], H_INT[1] / C_INT[0]
p('\n=== 2. Propane (3.000) and butane (3.030) rows: implied H/C atomic-mass ratio')
p('feasible r = H/C in [', d(r_lo, 6), ',', d(r_hi, 6), ']  (exact:', r_lo, ',', r_hi, ')')
p('CIAAW interval for H/C: [', d(r_true_lo, 6), ',', d(r_true_hi, 6), ']; integer masses give 1/12 =', d(F(1, 12), 6))
p('=> no admissible atomic weights reproduce both rows at 3-decimal precision:', r_hi < r_true_lo and r_hi < F(1, 12))

# ---------------------------------------------------------------- 3. methane mixtures
p('\n=== 3. Methane with non-hydrocarbon diluents (CO2, N2, O2, H2, H2O)')
co2_self = F(1)  # 1 g CO2 per g CO2 (counted as emitted CO2)
p('Cf(CH4) =', d(cf_co2(dict(C=1, H=4), IUPAC)), '; Cf(CO2 counted as CO2) = 1; N2,O2,H2,H2O = 0')
p('=> any such mixture has Cf <= Cf(CH4) =', d(cf_co2(dict(C=1, H=4), IUPAC)), '< 2.7495 (lower edge of 2.750)')

# ---------------------------------------------------------------- 4. FuelEU constants
REF = F('91.16'); T2025 = REF * (1 - F('0.02')); T2030 = REF * (1 - F('0.06'))
GWP_FEU = dict(CO2=1, CH4=25, N2O=298); GWP_AR5 = dict(CO2=1, CH4=28, N2O=265)
p('\n=== 4. Targets: T2025 =', T2025, '=', d(T2025, 4), '; T2030 =', T2030, '=', d(T2030, 4))

# ---------------------------------------------------------------- 5. OPS substitution
p('\n=== 5. OPS substitution: replace x MJ of fuel (WtW intensity a) by eta*x MJ of OPS electricity (counted at 0)')
p('dCB = x*(a - T*(1-eta));  dGHGIE > 0 iff a < A*(1-eta)')
for eta in (F('0.40'), F('0.45')):
    for T, lab in ((T2025, '2025'), (T2030, '2030')):
        p(f'  eta={d(eta,2)} target {lab}: OPS lowers CB iff a < {d(T*(1-eta),3)} gCO2e/MJ')
# worked example: ferry, HVO at berth, 1 GWh/yr shore electricity, eta = 0.45
E_el = F(1000) * F(3600)  # MWh -> MJ: 1000 MWh = 3.6e6 MJ
eta = F('0.45'); a = F(15); x = E_el / eta
dCB = x * (a - T2025 * (1 - eta))
p('  example: 1000 MWh OPS replacing HVO (a=15) aux generation, eta=0.45, 2025:')
p('    fuel energy displaced x =', d(x, 1), 'MJ; dCB =', d(dCB / 10**6, 2), 't CO2e (negative = worse)')

# ---------------------------------------------------------------- 6. wind and RWD with negative intensity
p('\n=== 6. Bio-LNG from wet manure (RED II Annex VI default E = -100 gCO2e/MJ), LCV 0.050 MJ/g (RED Annex III)')
LCV_bio = F('0.050'); Cf = F('2.750'); CfN2O = F('0.00011')
for slip, eng in ((F('0.2'), 'LNG Diesel'), (F('3.1'), 'LNG Otto MS')):
    E = F(-100)
    wtt = E - Cf / LCV_bio
    ttw_g = (1 - slip / 100) * (Cf * 1 + 0 * 25 + CfN2O * 298) + (slip / 100) * 25
    A = wtt + ttw_g / LCV_bio
    p(f'  {eng}: WtT={d(wtt,3)}  TtW={d(ttw_g/LCV_bio,3)}  GHGIE={d(A,4)}  with f_wind=0.95: {d(F("0.95")*A,4)}  (higher = worse)')
    p(f'     CB per MJ: no wind {d(T2025 - A,4)}, wind {d(T2025 - F("0.95")*A,4)}  -> loss {d((T2025-A)-(T2025-F("0.95")*A),4)} g/MJ')
    # threshold on E for negative intensity
    p(f'     GHGIE < 0 iff E < {d(-(A - E),4)}')

# ---------------------------------------------------------------- 7. RWD switching counterexample
p('\n=== 7. RWD = 2: ship fully on e-methanol (WtW 20) vs bio-methanol (WtW 15)')
p('  GHGIE(e-methanol) = 20*M/(2*M) =', F(20) / 2, '; GHGIE(bio-methanol) =', F(15))

# ---------------------------------------------------------------- 8. penalty per tonne CO2e
p('\n=== 8. Penalty per tonne CO2e of deficit = 2400*1e6/(41000*A) EUR/t')
for A in (T2025, F(91.16), F(95), F(100)):
    p(f'  A={d(A,2)}: {d(F(2400*10**6)/(41000*A),2)} EUR/tCO2e')

# ---------------------------------------------------------------- 9. cross-regulation
p('\n=== 9. Same physical fuel, different numbers')
p('  GWP CH4: FuelEU (RED Annex V C(4)) 25; MRV/ETS (Del. Reg 2020/1044, AR5) 28; IMO LCA 2024 (AR5) 28')
p('  GWP N2O: FuelEU 298; MRV/ETS 265; IMO 265')
for s, eng in ((F('3.1'), 'Otto MS FuelEU'), (F('3.5'), 'Otto MS IMO')):
    p(f'  slipped CH4 per g LNG, {eng}: FuelEU-GWP {d(s/100*25,4)} vs AR5 {d(s/100*28,4)} gCO2e')
p('  LCV [MJ/kg]: HFO 40.5 (FuelEU) / 40.2 (IMO); LFO 41.0 / 41.2; LNG 49.1 / 48.0; LPG 46.0 / 46.3 (propane), 45.7 (butane)')
p('  VLSFO energy: Annex IV 41 000 MJ/t; Annex II HFO row 40 500 MJ/t; IMO HFO(VLSFO) 40 200 MJ/t')
p('  WtT [g/MJ]: HFO 13.5 (FuelEU) / 16.8 VLSFO, 14.1 HSHFO (IMO); MGO 14.4 / 17.7')
p('  Cslip LNG Otto MS 3.1 (FuelEU, MRV) / 3.5 (IMO); LNG Diesel 0.2 / 0.15; boilers/steam turbines: none / 0.01')
p('  Same molecule, two LCVs in one table: CH4 0.0491 (LNG, e-LNG) vs 0.050 (bio-LNG via RED Annex III);')
p('                                         CH3OH 0.0199 (fossil, e-) vs 0.020 (bio-methanol via RED Annex III)')
# effect of the VLSFO energy convention on the penalty
p('  penalty if 40 500 were used instead of 41 000: x', d(F(41000) / F(40500), 5))

# ---------------------------------------------------------------- 10. f_wind literal double application
p('\n=== 10. Annex I: Eq (1) already contains f_wind; the text then multiplies by f_wind again')
for f in (F('0.99'), F('0.97'), F('0.95')):
    p(f'  f={d(f,2)}: once {d(f,4)}, literal twice {d(f*f,4)} (extra reward {d((f-f*f)*100,3)} % of intensity)')

open('work/exact_results.txt', 'w').write('\n'.join(out) + '\n')
