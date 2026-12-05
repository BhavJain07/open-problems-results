#!/usr/bin/env python3
"""Independent referee re-implementation of Thm 6.5 / Criterion C / LFC / I_0 (paper v3, Sec. 6),
written from the paper's statements only.  Input: gen8 TS3NIL1 stream (decoded here independently).
usage: mycert.py FILE [every]"""
import sys, struct, itertools
import numpy as np

MERS = {(1 << k) - 1 for k in range(0, 10)}

def decode(path):
    b = open(path, 'rb').read()
    assert b[:7] == b'TS3NIL1'
    n, a, s = b[8], b[9], b[10]
    codes = struct.unpack('<%dQ' % ((len(b) - 32) // 8), b[32:])
    return n, a, s, codes

def expand(code, n, a, s):
    c = [[0] * a for _ in range(a)]
    for x in range(a):
        for y in range(a):
            c[x][y] = code % s; code //= s
    T = [[a] * n for _ in range(n)]
    for x in range(a):
        for y in range(a):
            if c[x][y]: T[x][y] = a + c[x][y]
    return T

class PS:
    def __init__(self, T):
        self.T = T; n = self.n = len(T)
        self.z = T[T[0][0]][0]
        z = self.z
        for x in range(n):
            for y in range(n):
                for w in range(n):
                    assert T[T[x][y]][w] == z and T[x][T[y][w]] == z, "not 3-nil"
        self.N = [x for x in range(n) if all(T[x][y] == z and T[y][x] == z for y in range(n))]
        self.A = [x for x in range(n) if x not in self.N]
        self.Nmask = sum(1 << x for x in self.N)
        self.Amask = sum(1 << x for x in self.A)
        q = (1 << n)
        # R[X][y] = X{y}, L[X][y] = {y}X as masks
        R = np.zeros((q, n), dtype=np.int64); L = np.zeros((q, n), dtype=np.int64)
        for X in range(1, q):
            for y in range(n):
                r = 0; l = 0
                for x in range(n):
                    if X >> x & 1:
                        r |= 1 << T[x][y]; l |= 1 << T[y][x]
                R[X, y] = r; L[X, y] = l
        self.R, self.L = R, L
        PT = np.zeros((q, q), dtype=np.int64)
        for Y in range(1, q):
            lo = (Y & -Y).bit_length() - 1
            PT[:, Y] = PT[:, Y & (Y - 1)] | R[:, lo]
        PT[0, :] = 0
        self.PT = PT
        self.Z = 1 << z
        # fibre counts cL[X][P] = |N_P(X)|, cR[X][P] = |N'_P(X)|
        self.cL = np.zeros((q, q), dtype=np.int64); self.cR = np.zeros((q, q), dtype=np.int64)
        for X in range(1, q):
            self.cL[X] = np.bincount(PT[X, 1:], minlength=q)
            self.cR[X] = np.bincount(PT[1:, X], minlength=q)
        # twin signature
        self.sig = {}
        for X in range(1, q):
            k = (tuple(R[X]), tuple(L[X]))
            self.sig.setdefault(k, []).append(X)
        self.twin_of = {}
        for k, v in self.sig.items():
            for X in v: self.twin_of[X] = k
        self._mers = {}

    def twinsize(self, X): return len(self.sig[self.twin_of[X]])

    def mersenne_colour(self, P):
        if P not in self._mers:
            colL = self.cL[1:, P]; colR = self.cR[1:, P]
            self._mers[P] = all(int(v) in MERS for v in colL) and all(int(v) in MERS for v in colR)
        return self._mers[P]

def prodlist(cs):
    out = []
    for r in range(1, len(cs) + 1):
        for J in itertools.combinations(cs, r):
            p = 1
            for c in J: p *= (1 << c) - 1
            out.append(p)
    return sorted(out)

def partitions(n, m, mx=None):
    if mx is None: mx = n
    if m == 0:
        if n == 0: yield []
        return
    for x in range(min(n, mx), 0, -1):
        for rest in partitions(n - x, m - 1, x): yield [x] + rest

PLCACHE = {}
def singleton_form(vals, n, nN):
    vals = sorted(vals)
    f = len(vals)
    m = f.bit_length()
    if (1 << m) - 1 != f or m < 1 or m > nN: return False
    key = (n, m)
    if key not in PLCACHE:
        PLCACHE[key] = {tuple(prodlist(p)) for p in partitions(n, m)}
    return tuple(vals) in PLCACHE[key]

def iso3nil(T1, T2):
    n = len(T1)
    z1 = T1[T1[0][0]][0]; z2 = T2[T2[0][0]][0]
    A1 = [x for x in range(n) if any(T1[x][y] != z1 or T1[y][x] != z1 for y in range(n))]
    A2 = [x for x in range(n) if any(T2[x][y] != z2 or T2[y][x] != z2 for y in range(n))]
    if len(A1) != len(A2): return False
    for perm in itertools.permutations(A2):
        beta = {}; binv = {}; ok = True
        for i, x in enumerate(A1):
            for j, y in enumerate(A1):
                v1 = T1[x][y]; v2 = T2[perm[i]][perm[j]]
                if (v1 == z1) != (v2 == z2): ok = False; break
                if v1 == z1: continue
                if beta.get(v1, v2) != v2 or binv.get(v2, v1) != v1: ok = False; break
                beta[v1] = v2; binv[v2] = v1
            if not ok: break
        if ok: return True
    return False

def I0(P):
    out = []
    for X in range(1, 1 << P.n):
        fl = sorted(int(v) for v in P.cL[X] if v)
        fr = sorted(int(v) for v in P.cR[X] if v)
        out.append((bool(X & P.Amask), P.twinsize(X), tuple(fl), tuple(fr)))
    return sorted(out)

def commutative(T):
    n = len(T); return all(T[x][y] == T[y][x] for x in range(n) for y in range(n))

def certify(T):
    n = len(T); z = T[T[0][0]][0]
    N = [x for x in range(n) if all(T[x][y] == z and T[y][x] == z for y in range(n))]
    A = [x for x in range(n) if x not in N]
    pat = {}
    for a in A:
        k = (tuple(T[a][y] == z for y in range(n)), tuple(T[y][a] == z for y in range(n)))
        pat.setdefault(k, []).append(a)
    classes = list(pat.values())
    def twins(a, b): return all(T[a][y] == T[b][y] and T[y][a] == T[y][b] for y in range(n))
    split = [any(not twins(K[0], b) for b in K) for K in classes]
    if not any(split): return 'TWIN', None
    P = PS(T)
    nN = len(N)
    nonsplit_elts = [y for K, sp in zip(classes, split) if not sp for y in K]
    passing = {}  # class index -> list of (rep, k) distinct twin classes
    critC = True
    for i, (K, sp) in enumerate(zip(classes, split)):
        if not sp: continue
        Kmask = sum(1 << x for x in K)
        seen = set(); lst = []
        U = Kmask
        while U:
            sz = P.twinsize(U)
            k = (sz + 1).bit_length() - 1
            ok = (1 << k) - 1 == sz and k >= 1
            if ok:
                fl = [int(v) for v in P.cL[U] if v]; fr = [int(v) for v in P.cR[U] if v]
                ok = singleton_form(fl, n, nN) and singleton_form(fr, n, nN)
            if ok:
                for y in nonsplit_elts:
                    for Pc in (int(P.PT[U, 1 << y]), int(P.PT[1 << y, U])):
                        if Pc != P.Z and not P.mersenne_colour(Pc): ok = False
            if ok:
                els = [x for x in range(n) if U >> x & 1]
                if not all(twins(els[0], b) for b in els): critC = False
                key = P.twin_of[U]
                if key not in seen:
                    seen.add(key); lst.append((U, k))
            U = (U - 1) & Kmask
        passing[i] = lst
    if critC: return 'CRITC', None
    # LFC
    fixed = [(sum(1 << x for x in K), len(K)) for K, sp in zip(classes, split) if not sp]
    per = []
    for i, (K, sp) in enumerate(zip(classes, split)):
        if not sp: continue
        opts = []
        lst = passing[i]
        for r in range(1, len(lst) + 1):
            for comb in itertools.combinations(lst, r):
                if sum(k for _, k in comb) == len(K): opts.append(comb)
        per.append(opts)
    residuals = []; ncand = 0; niso = 0
    I0S = None
    for choice in itertools.product(*per):
        sigma = list(fixed) + [c for comb in choice for c in comb]
        ncand += 1
        F = [P.Z]
        for (U, _) in sigma:
            for (V, _) in sigma:
                c = int(P.PT[U, V])
                if c not in F: F.append(c)
        if len(F) > nN: continue  # (a)
        # S_Sigma: generator points 0..|A|-1, then colour points, then extra
        gens = [gi for gi, (_, k) in enumerate(sigma) for _ in range(k)]
        na = len(gens); assert na == len(A)
        zero = na  # colour index 0 = Z
        TS = [[zero] * n for _ in range(n)]
        for x in range(na):
            for y in range(na):
                c = int(P.PT[sigma[gens[x]][0], sigma[gens[y]][0]])
                TS[x][y] = na + F.index(c)
        if iso3nil(TS, T): niso += 1; continue  # (b)
        # (c) A1-A3
        ok = all(P.mersenne_colour(Pc) for Pc in F)
        if ok:
            union = set()
            for (U, _) in sigma: union |= set(P.sig[P.twin_of[U]])
            for X in range(1, 1 << n):
                lam = sum((int(P.cL[X, Pc]) + 1).bit_length() - 1 for Pc in F)
                rho = sum((int(P.cR[X, Pc]) + 1).bit_length() - 1 for Pc in F)
                if lam > n or rho > n: ok = False; break
                inS = bool(X & P.Amask) and lam == n and rho == n
                if inS != (X in union): ok = False; break
        if not ok: continue
        # residual: (d)
        if I0S is None: I0S = I0(P)
        PS2 = PS(TS)
        how = None
        if commutative(TS) != commutative(T): how = 'comm'
        if I0(PS2) != I0S: how = (how + '+I0') if how else 'I0'
        residuals.append((TS, how))
    if not residuals: return 'LFC', (ncand, niso)
    return 'RESIDUAL', residuals

if __name__ == '__main__':
    n, a, s, codes = decode(sys.argv[1])
    every = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    cnt = {}; nres = 0; unsettled = 0; nolfciso = 0
    for idx, code in enumerate(codes):
        if idx % every: continue
        T = expand(code, n, a, s)
        r, info = certify(T)
        cnt[r] = cnt.get(r, 0) + 1
        if r == 'LFC' and info[1] == 0: nolfciso += 1
        if r == 'RESIDUAL':
            nres += len(info)
            for TS, how in info:
                if how is None: unsettled += 1
            print('RES rec=%d code=%d cands=%d how=%s' % (idx, code, len(info), [h for _, h in info]))
    print('a=%d s=%d records=%d' % (a, s, len(codes[::every])), cnt, 'resid_cands=%d unsettled=%d LFC_without_iso_candidate=%d' % (nres, unsettled, nolfciso))
