"""Independent re-implementation of the profile criterion (audit2).

Written from the soundness argument, not from profile2.c. Differences in method:
 - profile space is a K-dimensional numpy boolean grid of side c+1 (c = r+1);
 - closure fixpoint by naive iteration using morphological dilation (scipy maximum_filter);
 - ~-components (||p-q||_inf <= 1) via scipy.ndimage.label with full 3^K structure;
 - branching on the coordinate with the FEWEST zero candidates;
 - gamma_r(G) and multisets recomputed independently.

usage: prof.py r m listfile [indices|all] [--kplus N]
Prints per graph: idx n gamma(file) gamma(recomputed) K multisets nodes full verdict
"""
import sys, itertools
from collections import deque
import numpy as np
from scipy import ndimage


def load(fn):
    out = []
    for line in open(fn):
        t = line.split()
        if not t:
            continue
        n, gm, rho = int(t[0]), int(t[1]), int(t[2])
        adj = [int(x, 16) for x in t[3:3 + n]]
        out.append((n, gm, rho, adj))
    return out


def apsp(n, adj):
    D = []
    for s in range(n):
        d = [None] * n
        d[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v in range(n):
                if (adj[u] >> v) & 1 and d[v] is None:
                    d[v] = d[u] + 1
                    q.append(v)
        assert all(x is not None for x in d), "disconnected"
        D.append(d)
    return D


def gamma_r(n, D, r):
    balls = [frozenset(v for v in range(n) if D[c][v] <= r) for c in range(n)]
    full = frozenset(range(n))
    for k in range(1, n + 1):
        for C in itertools.combinations(range(n), k):
            s = set()
            for c in C:
                s |= balls[c]
            if len(s) == n:
                return k
    return n


class Prof:
    def __init__(self, r, m, n, D, K):
        self.r, self.m, self.n, self.D, self.K = r, m, n, D, K
        self.c = r + 1
        self.shape = (self.c + 1,) * K
        self.P = np.indices(self.shape)  # P[i] = i-th coordinate
        self.struct = np.ones((3,) * K, dtype=bool)
        self.nodes = 0
        self.full = []

    def good(self, a):
        r, P = self.r, self.P
        g_ok = np.ones(self.shape, dtype=bool)
        for g in range(self.n):
            cov = np.zeros(self.shape, dtype=bool)
            for i, ai in enumerate(a):
                slack = r - self.D[ai][g]
                if slack >= 0:
                    cov |= (P[i] <= slack)
            g_ok &= cov
        return g_ok

    def closure(self, al):
        K, r, P = self.K, self.r, self.P
        while True:
            changed = False
            for i in range(K):
                size = [3] * K
                size[i] = 1
                dil = ndimage.maximum_filter(al.astype(np.uint8), size=size, mode='constant', cval=0).astype(bool)
                # support[p] = dil[p - e_i]
                sup = np.zeros_like(al)
                src = [slice(None)] * K
                dst = [slice(None)] * K
                src[i] = slice(0, self.c)
                dst[i] = slice(1, self.c + 1)
                sup[tuple(dst)] = dil[tuple(src)]
                bad = al & (P[i] >= 1) & (P[i] <= r) & ~sup
                if bad.any():
                    al = al & ~bad
                    changed = True
            if not changed:
                return al

    def comp_ok(self, mask):
        P, c, K, m = self.P, self.c, self.K, self.m
        for i in range(K):
            if not (mask & (P[i] == 0)).any():
                return False
            if not (mask & (P[i] == c)).any():
                return False
        for sz in range(2, m):
            for I in itertools.combinations(range(K), sz):
                x = mask.copy()
                for i in I:
                    x &= (P[i] == c)
                if not x.any():
                    return False
        return True

    def search(self, al, stop_on_full=False):
        self.nodes += 1
        al = self.closure(al)
        lab, nc = ndimage.label(al, structure=self.struct)
        P, K = self.P, self.K
        for comp in range(1, nc + 1):
            mask = (lab == comp)
            if not self.comp_ok(mask):
                continue
            counts = [int((mask & (P[i] == 0)).sum()) for i in range(K)]
            multi = [i for i in range(K) if counts[i] > 1]
            if not multi:
                self.full.append(mask)
                if stop_on_full:
                    return True
                continue
            i = min(multi, key=lambda j: counts[j])
            for z in np.argwhere(mask & (P[i] == 0)):
                z = tuple(int(x) for x in z)
                new = mask.copy()
                zi = np.zeros(self.shape, dtype=bool)
                zi[z] = True
                new &= ~(P[i] == 0) | zi
                for j in range(K):
                    if j != i:
                        new &= ~((P[j] == 0) & (P[i] != z[j]))
                if self.search(new, stop_on_full) and stop_on_full:
                    return True
        return False

    def multisets(self):
        for a in itertools.combinations_with_replacement(range(self.n), self.K):
            ok = True
            for g in range(self.n):
                if sum(1 for ai in a if self.D[ai][g] <= self.r) < self.m:
                    ok = False
                    break
            if ok:
                yield a


def realise(pr, a, mask):
    """Build H on the profiles of mask (edges ~), check it realises: capped distances
    from z_i equal coordinates, D dominates G x H, and gamma_r(H) >= m. Returns (ok, info)."""
    pts = [tuple(int(x) for x in p) for p in np.argwhere(mask)]
    idx = {p: t for t, p in enumerate(pts)}
    N = len(pts)
    adjH = [0] * N
    for t, p in enumerate(pts):
        for q in itertools.product(*[(x - 1, x, x + 1) for x in p]):
            if q != p and q in idx:
                adjH[t] |= 1 << idx[q]
    DH = apsp(N, adjH)
    K, c, r = pr.K, pr.c, pr.r
    z = [next(t for t, p in enumerate(pts) if p[i] == 0) for i in range(K)]
    for t, p in enumerate(pts):
        for i in range(K):
            if min(DH[z[i]][t], c) != p[i]:
                return False, "distmismatch"
    for g in range(pr.n):
        for h in range(N):
            if not any(pr.D[a[i]][g] + DH[z[i]][h] <= r for i in range(K)):
                return False, "nocover"
    gH = gamma_r(N, DH, r) if N <= 40 else None
    return True, f"H has {N} vertices, gamma_r(H)={gH}"


def main():
    args = sys.argv[1:]
    kplus = 0
    if '--kplus' in args:
        j = args.index('--kplus'); kplus = int(args[j + 1]); del args[j:j + 2]
    r, m, fn = int(args[0]), int(args[1]), args[2]
    G = load(fn)
    sel = range(len(G)) if len(args) < 4 or args[3] == 'all' else [int(x) for x in args[3].split(',')]
    for gi in sel:
        n, gm, rho, adj = G[gi]
        D = apsp(n, adj)
        g2 = gamma_r(n, D, r)
        K = m * g2 - 1 + kplus
        pr = Prof(r, m, n, D, K)
        nA = 0
        realised = []
        for a in pr.multisets():
            nA += 1
            al = pr.good(a)
            before = len(pr.full)
            pr.search(al, stop_on_full=(kplus > 0))
            if len(pr.full) > before:
                for mask in pr.full[before:]:
                    ok, info = realise(pr, a, mask)
                    realised.append((a, ok, info))
                if kplus > 0:
                    break
        verdict = "PROVEN" if not pr.full else "NOT_PROVEN"
        print(f"{gi} n={n} gamma_file={gm} gamma_mine={g2} K={K} multisets={nA} nodes={pr.nodes} full={len(pr.full)} {verdict}", flush=True)
        for a, ok, info in realised[:3]:
            print(f"   full config a={a} realised={ok} {info}", flush=True)


if __name__ == '__main__':
    main()
