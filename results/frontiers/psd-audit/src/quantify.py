"""Witnesses and capital understatement for the FRTB findings.
Reference ('repaired') matrix: Higham (2002) nearest correlation matrix in Frobenius norm.
Understatement of a portfolio x: 1 - K_reg/K_ref with K_reg = sqrt(max(0, x'Rx)), K_ref = sqrt(x'R+x)."""
import sys, itertools, json, numpy as np
sys.path.insert(0, __file__.rsplit('/',1)[0])
from frtb_matrices import *
rng = np.random.default_rng(20261212)

def nearcorr(A, tol=1e-12, it=10000):
    """Higham's alternating projections with Dykstra correction."""
    Y = A.copy(); dS = np.zeros_like(A)
    for _ in range(it):
        R = Y - dS; w, V = np.linalg.eigh(R); X = (V*np.maximum(w, 0))@V.T
        dS = X - R; Yn = X.copy(); np.fill_diagonal(Yn, 1)
        if np.linalg.norm(Yn-Y) < tol: Y = Yn; break
        Y = Yn
    return Y

def K(x, R): return np.sqrt(max(0.0, x@R@x))
def under(x, R, Rp): return 1 - K(x, R)/K(x, Rp)

out = {}
R = girr_rho(); RW = np.array([0.017,0.017,0.016,0.013,0.012,0.011,0.011,0.011,0.011,0.011])/np.sqrt(2)
names = ['3m','6m','1y','2y','3y','5y','10y','15y','20y','30y']
for s in ['medium','high','low']:
    Rs = scen(R, s); Rp = nearcorr(Rs)
    print(f'== GIRR {s}: lambda_min {np.linalg.eigvalsh(Rs)[0]:+.4f}; ||R - R+||_F = {np.linalg.norm(Rs-Rp):.4f}, max |entry change| = {np.abs(Rs-Rp).max():.4f}')
    # (a) all DV01-neutral 50/50 butterflies (wings short, body long) on tenor triples
    res = []
    for i, j, k in itertools.combinations(range(10), 3):
        d = np.zeros(10); d[i] = -0.5; d[j] = 1; d[k] = -0.5      # DV01 weights
        x = d*RW                                                # WS_k = RW_k * s_k with s_k proportional to DV01_k
        res.append((under(x, Rs, Rp), names[i], names[j], names[k], x@Rs@x))
    res.sort(reverse=True)
    zero = [r for r in res if r[4] < 0]
    print(f'  DV01-neutral 50/50 flies: {len(zero)}/120 get K_b = 0; median understatement {np.median([r[0] for r in res]):.1%}; worst 5:', [(f'{a}/{b}/{c}', f'{u:.0%}') for u, a, b, c, _ in res[:5]])
    # (b) DV01-neutral regression-weighted flies: choose wing ratio minimizing K_reg (what an optimiser would do)
    best = []
    for i, j, k in itertools.combinations(range(10), 3):
        for w in np.linspace(0.05, 0.95, 91):
            d = np.zeros(10); d[i] = -w; d[j] = 1; d[k] = -(1-w); x = d*RW
            best.append((under(x, Rs, Rp), names[i], names[j], names[k], w))
    best.sort(reverse=True)
    print(f'  DV01-neutral flies, any wing split: {sum(1 for b in best if b[0] > 0.999999)}/{len(best)} grid points with K_b = 0')
    # (c) random DV01-neutral books on all 10 tenors
    us = []; nz = 0
    for _ in range(20000):
        d = rng.normal(size=10); d -= d.mean(); x = d*RW
        u = under(x, Rs, Rp); us.append(u); nz += (x@Rs@x < 0)
    us = np.array(us)
    print(f'  random DV01-neutral books: P(K_b=0) = {nz/len(us):.2%}; understatement median {np.median(us):.1%}, 90th pct {np.quantile(us,0.9):.1%}, 99th pct {np.quantile(us,0.99):.1%}')
    # (d) random books (no neutrality)
    us2 = []; nz2 = 0
    for _ in range(20000):
        x = rng.normal(size=10)*RW; us2.append(under(x, Rs, Rp)); nz2 += (x@Rs@x < 0)
    print(f'  random unconstrained books: P(K_b=0) = {nz2/len(us2):.2%}; understatement median {np.median(us2):.1%}, 99th pct {np.quantile(us2,0.99):.1%}')
    out[f'GIRR_{s}'] = dict(lam=float(np.linalg.eigvalsh(Rs)[0]), fly_zero=len(zero), dv01_neutral_pzero=nz/len(us),
                           dv01_neutral_median=float(np.median(us)), dv01_neutral_p90=float(np.quantile(us,0.9)),
                           random_pzero=nz2/len(us2))

# The butterfly witness
x = np.zeros(10); x[[1,4,7]] = [-1,2,-1]
Rp = nearcorr(R)
print('\nButterfly WS=(-1,2,-1) at 6m/3y/15y: x\'Rx =', x@R@x, ' K_ref/||x|| =', K(x, Rp)/np.linalg.norm(x), ' K_ref/sum|WS| =', K(x,Rp)/4)
print('   DV01 legs (USD, RW/sqrt2): ', np.round(x[[1,4,7]]/RW[[1,4,7]]/ (x[4]/RW[4]), 3), '(3y leg = 1)')
# 3x3 angle check
r12, r23, r13 = R[1,4], R[4,7], R[1,7]
print('   angle check: arccos', np.degrees(np.arccos(r12)), '+', np.degrees(np.arccos(r23)), '<', np.degrees(np.arccos(r13)), '; implied lower bound for rho(6m,15y):', np.cos(np.arccos(r12)+np.arccos(r23)))

# Vega: single underlying, 5 option maturities (all risk classes, MAR21.93/94)
Kv = opt_kernel(); Kp = nearcorr(Kv)
e, V = np.linalg.eigh(Kv); v = V[:,0]
print('\nVega option-maturity kernel: lambda_min', e[0], 'eigvec', np.round(v/np.abs(v).max(),3))
for xv in ([1,-2,1,0,0],[0,1,-2,0,1],[1,-1,-1,0,1],[2,-3,0,-1,2],[1,-2,0,0,1],[3,-5,1,-1,2]):
    xv = np.array(xv, float); print('   vega witness', xv.astype(int), 'x\'Rx =', round(xv@Kv@xv, 5), ' low:', round(xv@scen(Kv,'low')@xv,5))

# CSR NS inter-bucket gamma (BIS), medium: index-vs-single-name basis book
G = csr_gamma('BIS'); e, V = np.linalg.eigh(G); v = V[:,0]; v = v/np.abs(v).max()
print('\nCSR gamma lambda_min', e[0])
S = np.zeros(18); S[:15] = 1.0; S[[7]] = 1.0; S[16] = S[17] = -1.0
for a in [1, 2, 3, 4, 5]:
    S = np.zeros(18); S[[0,1,2,3,4,5,6,7, 8,9,10,11,12,13,14]] = 1.0; S[16] = -a; S[17] = -a
    print(f'   15 single-name buckets long 1 each, IG and HY index short {a} each: sum K^2 + sum gamma S S = {S@G@S:+.3f}')
# Equity gamma (high): long single stocks buckets 1-10, short indices 12/13
Ge = scen(equity_gamma(), 'high')
for a in [1, 2, 3, 4]:
    S = np.zeros(13); S[:10] = 1.0; S[11] = S[12] = -a
    print(f'   Equity high: 10 single-name buckets long 1, indices 12 & 13 short {a}: {S@Ge@S:+.3f} (medium: {S@equity_gamma()@S:+.3f})')
json.dump(out, open(__file__.rsplit('/',2)[0]+'/data/quantify.json','w'), indent=1)
