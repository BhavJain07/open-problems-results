"""PSD / copositivity audit of the transcribed SIMM and insurance matrices.
Insurance aggregations take nonnegative inputs (sub-module SCRs), so the relevant property for
a negative radicand is copositivity: min over x>=0, |x|=1 of x'Mx. We compute it exactly for
small n by enumerating principal submatrices (KKT: the minimiser is an eigenvector of some
principal submatrix with nonnegative entries)."""
import re, json, itertools, sys, numpy as np
D = __file__.rsplit('/',2)[0] + '/data/'

def parse_insurance():
    txt = open(D+'insurance_params.md').read(); out = {}
    for blk in re.findall(r'```matrix\n(.*?)```', txt, re.S):
        hdr = dict(re.findall(r'^(\w+): (.*)$', blk, re.M))
        lines = blk.split('labels:')[1].strip().split('\n')[1:]
        M = np.array([[float(v) for v in l.split()[1:]] for l in lines if l.strip()])
        out[hdr['id']] = (M, hdr.get('source','')[:120], hdr.get('status',''))
    return out

def parse_simm():
    txt = open(D+'simm_params.md').read(); out = {}
    for name, body in re.findall(r'```matrix name=(\S+) dim=\S+\n(.*?)```', txt, re.S):
        rows = [l for l in body.split('\n') if l.strip() and not l.startswith('#')]
        out[name] = np.array([[float(v) for v in r.split()] for r in rows])
    sc = {}
    for name, body in re.findall(r'```scalars name=(\S+)\n(.*?)```', txt, re.S):
        for k, v in re.findall(r'^(\w+) = ([-\d.]+)', body, re.M): sc[(name, k)] = float(v)
    return out, sc

def copositive_min(M):
    n = len(M); best = (np.inf, None)
    if n > 16: return None
    for k in range(1, n+1):
        for sub in itertools.combinations(range(n), k):
            e, V = np.linalg.eigh(M[np.ix_(sub, sub)])
            for j in range(k):
                v = V[:, j]
                if np.all(v >= -1e-12) or np.all(v <= 1e-12):
                    if e[j] < best[0]:
                        x = np.zeros(n); x[list(sub)] = np.abs(v); best = (e[j], x)
    return best

if __name__ == '__main__':
    res = {}
    print('=== insurance')
    for k, (M, src, st) in parse_insurance().items():
        e = np.linalg.eigvalsh(M)[0]; neg = (M < 0).any()
        cp = copositive_min(M) if e < -1e-12 else None
        res[k] = dict(n=len(M), mineig=float(e), has_negative_entries=bool(neg),
                      copositive_min=None if cp is None else float(cp[0]))
        flag = 'NOT PSD' if e < -1e-12 else ''
        print(f'{k:55s} n={len(M):3d} mineig={e:+.4f} negEntries={neg} {flag} ' + (f'copos_min={cp[0]:+.4f}' if cp else ''))
    Z = json.load(open(D+'insurance_s2_natcat_zone_matrices.json'))
    mats = Z['matrices']; items = mats.items() if isinstance(mats, dict) else enumerate(mats)
    nz = 0; worst = []
    for k, v in items:
        if isinstance(v, dict):
            k = v.get('id', k); v = next(v[f] for f in ('matrix','values','rows','M') if f in v)
        M = np.array(v, float)
        if M.ndim != 2 or len(M) < 2: continue
        e = np.linalg.eigvalsh(M)[0]; nz += 1
        worst.append((e, k, len(M), bool((M < 0).any())))
    worst.sort()
    print('zone matrices:', nz, ' non-PSD:', sum(1 for w in worst if w[0] < -1e-9), ' any negative entries:', any(w[3] for w in worst))
    for w in worst[:6]: print('   ', w)
    print('=== SIMM')
    S, sc = parse_simm()
    for k, M in S.items():
        if M.shape[0] != M.shape[1]: continue
        print(f'{k:30s} n={len(M):3d} mineig={np.linalg.eigvalsh(M)[0]:+.5f}')
    for v in ['v29', 'v28']:
        R = S[f'IR_tenor_rho_{v}']; phi = sc[(f'IR_scalars_{v}', 'phi_subcurve')]
        ri = sc[(f'IR_scalars_{v}', 'rho_inflation_yield')]; rx = sc[(f'IR_scalars_{v}', 'rho_xccybasis_yield_or_inflation')]
        for nc in [1, 2, 5, 7]:
            Phi = (1-phi)*np.eye(nc) + phi*np.ones((nc, nc)); C = np.kron(Phi, R); n = len(C)
            M = np.eye(n+2); M[:n,:n] = C; M[n,:n] = M[:n,n] = ri; M[n+1,:n+1] = M[:n+1,n+1] = rx
            print(f'SIMM {v} IR full currency: {nc} sub-curves + infl + xccy: n={n+2} mineig={np.linalg.eigvalsh(M)[0]:+.5f}')
        print(f'SIMM {v} IR curvature (rho^2): mineig={np.linalg.eigvalsh(R**2)[0]:+.5f}')
    json.dump(res, open(D+'insurance_mineig.json', 'w'), indent=1)
