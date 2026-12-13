# Independent brute-force checks (2026-12-12).
# (1) On a 4x6 brick-wall torus: build the honeycomb graph, take NNN pairs = pairs at graph
#     distance exactly 2 (checked to have a unique common neighbour), enumerate all 2^24
#     configurations, and check: E_min = -3N/4, ground states = "every spin agrees with >= 2 of
#     its 3 neighbours", and #ground states = Tr (armchair transfer)^(L/2) from xgate.py.
# (2) Strip transfers of strips.py (modes cc and relax, P=4): Tr M^(L/2) equals the brute-force
#     count of x-periodic strip configurations obeying exactly the constraints the bounds use.
import numpy as np, itertools
from xgate import apply_layer
import strips

def torus(H, L):
    idx = lambda x, y: (y % H) * L + (x % L)
    N = H * L; nb = [set() for _ in range(N)]
    for y in range(H):
        for x in range(L):
            for (u, v) in [((x, y), (x + 1, y))] + ([((x, y), (x, y + 1))] if (x + y) % 2 == 0 else []):
                a, b = idx(*u), idx(*v); nb[a].add(b); nb[b].add(a)
    return N, [sorted(s) for s in nb], idx

def check_torus(H=4, L=6):
    N, nb, idx = torus(H, L)
    assert all(len(s) == 3 for s in nb)
    nn = sorted({tuple(sorted((i, j))) for i in range(N) for j in nb[i]})
    nnn = set()
    for i in range(N):
        for j, k in itertools.combinations(nb[i], 2):
            nnn.add(tuple(sorted((j, k))))
    for (j, k) in nnn:
        assert k not in nb[j]
        assert len(set(nb[j]) & set(nb[k])) == 1, "NNN pair with >1 common neighbour"
    assert len(nn) == 3 * N // 2 and len(nnn) == 3 * N
    c = np.arange(1 << N, dtype=np.uint32)
    spin = lambda i: (((c >> i) & 1).astype(np.int8) * 2 - 1)
    S = [spin(i) for i in range(N)]
    E4 = np.zeros(len(c), np.int32)                     # 4*E, J1=1, J2=-1/4
    for i, j in nn: E4 -= 4 * (S[i] * S[j]).astype(np.int32)
    for j, k in nnn: E4 += (S[j] * S[k]).astype(np.int32)
    emin = E4.min(); gs = E4 == emin
    rule = np.ones(len(c), bool)
    for i in range(N):
        agree = sum((S[i] == S[j]).astype(np.int8) for j in nb[i])
        rule &= agree >= 2
    v = np.zeros(4 ** H); M = []
    for k in range(4 ** H):
        e = np.zeros(4 ** H); e[k] = 1; M.append(apply_layer(apply_layer(e, H, 1), H, 0))
    M = np.array(M).T
    tr = round(np.trace(np.linalg.matrix_power(M, L // 2)))
    print("torus %dx%d: N=%d  E_min/N=%s  #GS=%d  rule==GS:%s  Tr M^%d=%d" %
          (H, L, N, emin / 4 / N, gs.sum(), bool((gs == rule).all()), L // 2, tr))
    assert emin * 1 == -3 * N and (gs == rule).all() and gs.sum() == tr

def check_strip(P, mode, L=6):
    m = P - 1 if mode == 'cc' else P
    off = 1 if mode == 'cc' else 0
    L0 = strips.layer_ops(m, 0, mode); L1 = strips.layer_ops(m, 1, mode)
    M = np.array([strips.apply(strips.apply(e, m, L1), m, L0) for e in np.eye(4 ** m)]).T
    tr = round(np.trace(np.linalg.matrix_power(M, L // 2)))
    # brute force: local rows l=0..m-1 (global y=l+off), x-periodic with L columns
    cnt = 0
    for cfg in range(1 << (m * L)):
        s = lambda x, l: (cfg >> (l * L + x % L)) & 1
        ok = True
        for l in range(m):
            for x in range(L):
                h = (s(x - 1, l) == s(x, l)) + (s(x + 1, l) == s(x, l))
                gy = l + off
                pl = l + 1 if (x + gy) % 2 == 0 else l - 1   # rung partner row
                if 0 <= pl < m:
                    need = h + (s(x, pl) == s(x, l)) >= 2
                elif mode == 'cc':                           # partner is an all-'+' row
                    need = h + (s(x, l) == 1) >= 2
                else:                                        # relax: row validity only
                    need = h >= 1
                if not need: ok = False; break
            if not ok: break
        cnt += ok
    print("strip mode=%s P=%d L=%d: brute=%d  Tr M^%d=%d" % (mode, P, L, cnt, L // 2, tr))
    assert cnt == tr

if __name__ == "__main__":
    check_torus(4, 6)
    check_strip(4, 'cc', 6)
    check_strip(4, 'relax', 4)
    print("ALL CHECKS PASSED")
