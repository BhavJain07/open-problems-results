# Exact-arithmetic Collatz-Wielandt certificate for the strip bounds of strips.py (2026-12-12).
# The float Perron approximation from strips.py is only used to choose an integer test vector X;
# M X is then computed exactly in int64 (overflow excluded a priori), and
#   r_lo = min_{X_i>0} (MX)_i / X_i,   r_hi = max_i (MX)_i / X_i   (X > 0 for r_hi)
# are evaluated exactly with Python integers (rational comparisons by cross-multiplication).
# Then rho(M) >= r_lo (X >= 0, X != 0) and rho(M) <= r_hi (X > 0).  Output: exact fractions
# and the induced entropy bounds, rounded outward.
import sys, numpy as np, mpmath as mp
import strips
Gi = strips.G.astype(np.int64)
def single_i(kind): return strips.single(kind).astype(np.int64)
def apply_i(v, m, ops, track=None):
    T = v.reshape((4,) * m)
    for op in ops:
        if op[0] == 'pair':
            l = op[1]; T = np.tensordot(Gi, T, axes=([2, 3], [l, l + 1])); T = np.moveaxis(T, (0, 1), (l, l + 1))
        else:
            l = op[1]; T = np.tensordot(single_i(op[2]), T, axes=([1], [l])); T = np.moveaxis(T, 0, l)
        if track is not None: track.append(int(T.max()))
    return T.reshape(-1)
def float_perron(P, mode, m, L0, L1):
    mv = lambda v: strips.apply(strips.apply(v, m, L1), m, L0)
    x = np.ones(4 ** m)
    for it in range(3000):
        y = mv(x); y /= y.max()
        if it > 20 and np.abs(y - x).max() < 1e-13: return y
        x = y
    return x
def certify(P, mode, sides=('lo', 'hi')):
    m = P - 1 if mode == 'cc' else P
    L0 = strips.layer_ops(m, 0, mode); L1 = strips.layer_ops(m, 1, mode)
    mvi = lambda v, tr=None: apply_i(apply_i(v, m, L1, tr), m, L0, tr)
    # a-priori overflow control: every intermediate entry is <= max(X) * (same intermediate on 1)
    tr = []; mvi(np.ones(4 ** m, np.int64), tr); growth = max(tr)
    K = 62 - int(np.ceil(np.log2(growth))) - 1
    assert K >= 30, (P, mode, growth)
    x = float_perron(P, mode, m, L0, L1)
    out = {}
    for side in sides:
        if side == 'lo': X = np.floor(x * 2.0 ** K).astype(np.int64)              # X >= 0, X != 0
        else:            X = np.ceil((x + 1e-6) * 2.0 ** K).astype(np.int64) + 1   # X > 0
        assert X.max() <= 2 ** K + 2 ** (K - 15) and X.min() >= 0 and X.max() * growth < 2 ** 63
        Y = mvi(X)
        bn, bd = None, None
        for c0 in range(0, len(X), 1 << 22):          # chunked to bound memory
            xs, ys = X[c0:c0 + (1 << 22)].tolist(), Y[c0:c0 + (1 << 22)].tolist()
            for a, b in zip(ys, xs):
                if b == 0: continue
                if bn is None or (a * bd < bn * b if side == 'lo' else a * bd > bn * b): bn, bd = a, b
        del Y
        out[side] = (bn, bd)
    mp.mp.dps = 40
    if 'hi' not in out: out['hi'] = (0, 1)        # not computed (reported as -inf)
    if 'lo' not in out: out['lo'] = (0, 1)
    lo = mp.mpf(out['lo'][0]) / out['lo'][1]; hi = mp.mpf(out['hi'][0]) / out['hi'][1]
    slo = mp.log(lo) / (2 * P); shi = mp.log(hi) / (2 * P)
    print("%-5s P=%2d K=%d  rho in [%s, %s]  ln(r_lo)/2P=%s  ln(r_hi)/2P=%s" %
          (mode, P, K, mp.nstr(lo, 15), mp.nstr(hi, 15), mp.nstr(slo, 15), mp.nstr(shi, 15)), flush=True)
    return slo, shi
if __name__ == "__main__":
    modes = sys.argv[3].split(',') if len(sys.argv) > 3 else ('cc', 'relax')
    for P in range(int(sys.argv[1]), int(sys.argv[2]) + 1, 2):
        for mode in modes:
            # only the side that yields an entropy bound is needed: cc -> lower, relax -> upper
            certify(P, mode, ('lo', 'hi') if len(sys.argv) <= 3 else (('lo',) if mode == 'cc' else ('hi',)))
