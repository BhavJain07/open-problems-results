"""Minimal non-PSD principal submatrices of FRTB inter-bucket gamma matrices, and whether the
MAR21.4(5)(b) alternative S_b specification can repair a negative across-bucket sum.
Key point: if each bucket holds one risk factor, K_b = |WS_b| and S_b = WS_b already lies in
[-K_b, K_b], so the alternative specification changes nothing and the sum stays negative."""
import sys, itertools, numpy as np
sys.path.insert(0, __file__.rsplit('/',1)[0])
from frtb_matrices import *

def minimal(M, s, labels, maxk=6):
    S = scen(M, s); n = len(S)
    for k in range(2, maxk+1):
        best = None
        for sub in itertools.combinations(range(n), k):
            e, V = np.linalg.eigh(S[np.ix_(sub, sub)])
            if e[0] < -1e-12 and (best is None or e[0] < best[0]): best = (e[0], sub, V[:,0])
        if best:
            e, sub, v = best
            return k, e, [labels[i] for i in sub], v/np.abs(v).max()
    return None

csrlab = [str(b) for b in range(1,19)]
for var in ['BIS','EU']:
    for s in ['medium','high','low']:
        r = minimal(csr_gamma(var), s, csrlab)
        print('CSR NS gamma', var, s, r and (r[0], round(r[1],4), r[2], np.round(r[3],3)))
G = csr_gamma('BIS'); print('CSR gamma rows 1,9,17,18 (BIS):'); print(G[np.ix_([0,8,16,17],[0,8,16,17])])
print('sector table eigen min', np.linalg.eigvalsh(csr_sector())[0])
eqlab = [str(b) for b in range(1,14)]
for s in ['medium','high','low']:
    r = minimal(equity_gamma(), s, eqlab, maxk=13)
    print('Equity gamma', s, r and (r[0], round(r[1],4), r[2], np.round(r[3],3)))
ctp = csr_gamma('BIS', 16)
for s in ['medium','high','low']:
    r = minimal(ctp, s, csrlab[:16])
    print('CTP gamma', s, r and (r[0], round(r[1],4), r[2], np.round(r[3],3)))
