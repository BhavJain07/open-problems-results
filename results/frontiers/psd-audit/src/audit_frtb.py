"""Minimum eigenvalue of every FRTB-SA correlation structure under the three MAR21.6 scenarios."""
import sys, json, numpy as np
sys.path.insert(0, __file__.rsplit('/',1)[0])
from frtb_matrices import *

S3 = ['medium','high','low']
rows = []
def rec(name, M, note=''):
    ev = {s: float(np.linalg.eigvalsh(scen(M, s))[0]) for s in S3}
    rows.append(dict(name=name, n=len(M), **ev, note=note))
    flag = ''.join('X' if ev[s] < -1e-12 else '.' for s in S3)
    print(f'{name:58s} n={len(M):4d}  med {ev["medium"]:+.5f}  high {ev["high"]:+.5f}  low {ev["low"]:+.5f}  [{flag}] {note}')

print('--- GIRR delta (intra-bucket)')
rec('GIRR delta tenor matrix (exact formula) 10x10', girr_rho())
rec('GIRR delta Table 2 as printed (0.1%) 10x10', girr_table2())
rec('GIRR delta, unfloored kernel exp(-0.03 r)', ratio_kernel(GIRR_T, 0.03))
rec('GIRR bucket: 1 curve + inflation + xccy', girr_bucket(1))
rec('GIRR bucket: 2 curves + inflation + xccy', girr_bucket(2))
rec('GIRR bucket: 3 curves + 2 inflation + xccy', girr_bucket(3, 2))
print('  d352 low scenario (0.75 rho) on tenor matrix:', np.linalg.eigvalsh(scen(girr_rho(), 'low_d352'))[0])
print('--- GIRR inter-bucket')
rec('GIRR gamma 50% (5 currencies)', equicorr(5, 0.5))
G = equicorr(3, 0.5); G[0,1]=G[1,0]=G[0,2]=G[2,0]=0.8
rec('EU GIRR gamma: EUR + 2 ERM-II narrow-band ccys (80%)', G, 'Art.325ag(2); needs >=2 such ccys')
print('--- GIRR vega / curvature')
rec('Option-maturity kernel exp(-0.01 r), 5x5 (MAR21.93/94)', opt_kernel())
rec('GIRR vega 25x25 (option x underlying maturity)', girr_vega())
rec('GIRR curvature gamma 25% (5 ccys)', equicorr(5, 0.25))
print('--- CSR non-securitisation')
for n in [1,2,3]:
    rec(f'CSR NS bucket 1-15: {n} names x 5 tenors x 2 bases', csr_bucket(n))
    rec(f'CSR NS index bucket 17/18: {n} names', csr_bucket(n, name=0.80))
rec('CSR NS gamma 18x18 (BIS rating scope)', csr_gamma('BIS'))
rec('CSR NS gamma 18x18 (EU/UK/US23 rating scope)', csr_gamma('EU'))
rec('CSR NS vega: 1 name x 5 option maturities', vega_nongirr(equicorr(1,0.35)))
rec('CSR NS vega: 2 names x 5 option maturities', vega_nongirr(equicorr(2,0.35)))
rec('CSR NS curvature: 3 names (0.35^2)', equicorr(3, 0.35**2))
G = csr_gamma('BIS')**2
rec('CSR NS curvature gamma (squared) 18x18', G)
print('--- CSR securitisation')
for n in [1,2,3]:
    rec(f'CSR CTP bucket: {n} names (basis 99%)', csr_bucket(n, basis=0.99))
    rec(f'CSR non-CTP bucket: {n} tranches (40/80/99.9)', csr_bucket(n, name=0.40, tenor=0.80))
rec('CSR CTP gamma 16x16', csr_gamma('BIS', 16))
print('--- Equity')
for r, b in [(0.15,'1-4'),(0.25,'5-8'),(0.075,'9'),(0.125,'10'),(0.80,'12-13')]:
    for n in [2,3]:
        rec(f'Equity bucket {b}: {n} names x (spot, repo), rho={r}', equity_bucket(n, r))
rec('Equity gamma 13x13', equity_gamma())
rec('Equity vega: 1 name x 5 option maturities', vega_nongirr(np.eye(1)))
print('--- Commodity')
for b, r in [(1,0.55),(2,0.95),(3,0.40),(4,0.80),(9,0.15)]:
    for n in [1,2]:
        rec(f'Commodity bucket {b}: {n} cty x 11 tenors x 2 locations, rho_cty={r}', commodity_bucket(n, r))
rec('Commodity gamma 11x11', commodity_gamma())
print('--- FX')
rec('FX gamma 60% (6 pairs)', equicorr(6, 0.6))
rec('FX vega: 1 pair x 5 option maturities', vega_nongirr(np.eye(1)))
json.dump(rows, open(__file__.rsplit('/',2)[0]+'/data/frtb_mineig.json','w'), indent=1)
