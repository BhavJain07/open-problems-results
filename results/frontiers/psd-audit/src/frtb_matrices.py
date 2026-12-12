"""Builders for every FRTB-SA (Basel MAR21) correlation structure, per scenario.
Parameters: MAR21.39-21.101 (see ../data/frtb_params.md for verbatim text and sources)."""
import numpy as np, itertools

GIRR_T = np.array([0.25,0.5,1,2,3,5,10,15,20,30])
VEGA_T = np.array([0.5,1,3,5,10])
CSR_T  = np.array([0.5,1,3,5,10])
COM_T  = np.array([0,0.25,0.5,1,2,3,5,10,15,20,30])

def ratio_kernel(T, theta, floor=None):
    T = np.asarray(T, float)
    D = np.abs(T[:,None]-T[None,:])/np.minimum(T[:,None],T[None,:])
    K = np.exp(-theta*D)
    return np.maximum(K, floor) if floor is not None else K

def scen(M, s):
    """MAR21.6 applied to every off-diagonal correlation."""
    M = np.array(M, float); n = len(M); off = ~np.eye(n, dtype=bool); R = M.copy()
    if s == 'high': R[off] = np.minimum(1.25*M[off], 1.0)
    elif s == 'low': R[off] = np.maximum(2*M[off]-1, 0.75*M[off])
    elif s == 'low_d352': R[off] = 0.75*M[off]
    return R

def girr_table2():
    """Printed MAR21.46 Table 2 (formula rounded to 0.1%)."""
    return np.round(girr_rho()*1000)/1000

def girr_rho(theta=0.03, floor=0.40):
    return ratio_kernel(GIRR_T, theta, floor)

def girr_bucket(n_curves=2, inflation=1, xccy=1, base=None):
    """Full GIRR delta bucket: curves x tenors (21.45-21.47), inflation (21.48, 99.9% between
    inflation curves per FAQ), xccy basis (21.49)."""
    R = girr_rho() if base is None else base
    labels = []; n = 10*n_curves + inflation + xccy
    M = np.eye(n)
    for c in range(n_curves):
        for d in range(n_curves):
            M[10*c:10*c+10, 10*d:10*d+10] = R*(1.0 if c == d else 0.999)
    i0 = 10*n_curves
    for a in range(inflation):
        M[i0+a, :i0] = M[:i0, i0+a] = 0.40
        for b in range(inflation):
            if a != b: M[i0+a, i0+b] = 0.999
    # xccy: 0 with everything (already 0)
    return M

def girr_vega():
    """MAR21.93: rho = min(rho_opt * rho_und, 1), alpha = 1%, option x underlying maturities."""
    K = ratio_kernel(VEGA_T, 0.01)
    return np.minimum(np.kron(K, K), 1.0)

def opt_kernel():
    return ratio_kernel(VEGA_T, 0.01)

def vega_nongirr(rho_delta_names):
    """MAR21.94: rho = min(rho_delta * rho_option_maturity, 1)."""
    return np.minimum(np.kron(rho_delta_names, opt_kernel()), 1.0)

def equicorr(n, r):
    return (1-r)*np.eye(n) + r*np.ones((n,n))

def csr_bucket(n_names, name=0.35, tenor=0.65, basis=0.999, n_tenor=5, n_basis=2):
    return np.kron(np.kron(equicorr(n_names, name), equicorr(n_tenor, tenor)), equicorr(n_basis, basis))

def equity_bucket(n_names, r):
    """names x {spot, repo}; same issuer spot/repo 99.9%; different issuers: r (spot-spot,
    repo-repo), 0.999 r (spot-repo)."""
    return np.kron(equicorr(n_names, r), equicorr(2, 0.999))

def commodity_bucket(n_cty, rcty, n_tenor=11, n_loc=2):
    return np.kron(np.kron(equicorr(n_cty, rcty), equicorr(n_tenor, 0.99)), equicorr(n_loc, 0.999))

CSR_SECTOR_UT = {   # MAR21.57 Table 5, groups 1/9,2/10,...,7/15,8,16,17,18
 0:[0.75,0.10,0.20,0.25,0.20,0.15,0.10,0.00,0.45,0.45],
 1:[0.05,0.15,0.20,0.15,0.10,0.10,0.00,0.45,0.45],
 2:[0.05,0.15,0.20,0.05,0.20,0.00,0.45,0.45],
 3:[0.20,0.25,0.05,0.05,0.00,0.45,0.45],
 4:[0.25,0.05,0.15,0.00,0.45,0.45],
 5:[0.05,0.20,0.00,0.45,0.45],
 6:[0.05,0.00,0.45,0.45],
 7:[0.00,0.45,0.45],
 8:[0.00,0.00],
 9:[0.75]}
def csr_sector():
    S = np.eye(11)
    for i, row in CSR_SECTOR_UT.items():
        for j, v in enumerate(row):
            S[i, i+1+j] = S[i+1+j, i] = v
    return S

def csr_gamma(variant='BIS', n_buckets=18):
    """MAR21.57: gamma = gamma_rating * gamma_sector over buckets 1..18."""
    S = csr_sector()
    grp = lambda b: (b-1) % 7 if b <= 14 else (7 if b in (8,) else None)
    def group(b):
        if 1 <= b <= 7: return b-1
        if 9 <= b <= 15: return b-9
        return {8:7, 16:8, 17:9, 18:10}[b]
    def rating(b):
        if 1 <= b <= 8: return 'IG'
        if 9 <= b <= 15: return 'HY'
        return {16:None, 17:'IG', 18:'HY'}[b]
    G = np.eye(n_buckets)
    for b in range(1, n_buckets+1):
        for c in range(1, n_buckets+1):
            if b == c: continue
            gs = 1.0 if group(b) == group(c) else S[group(b), group(c)]
            if variant == 'BIS':
                gr = 0.5 if (b <= 15 and c <= 15 and rating(b) != rating(c)) else 1.0
            else:  # EU/UK/US2023: rating factor also for index buckets
                rb, rc = rating(b), rating(c)
                gr = 0.5 if (rb and rc and rb != rc) else 1.0
            G[b-1, c-1] = gr*gs
    return G

def equity_gamma():
    G = np.eye(13)
    for b in range(1, 14):
        for c in range(1, 14):
            if b == c: continue
            if b == 11 or c == 11: g = 0.0
            elif b <= 10 and c <= 10: g = 0.15
            elif {b, c} == {12, 13}: g = 0.75
            else: g = 0.45
            G[b-1, c-1] = g
    return G

def commodity_gamma():
    G = np.eye(11)
    for b in range(11):
        for c in range(11):
            if b != c: G[b, c] = 0.0 if (b == 10 or c == 10) else 0.20
    return G
