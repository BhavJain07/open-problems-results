#!/usr/bin/env python3
"""groups.py nmin nmax > groups.txt
Generate multiplication tables of many finite groups of order in [nmin, nmax]:
  * all metacyclic presentations <a,b | a^m, b^k = a^s, b^-1 a b = a^r>
  * A x| Z_k for A = Z_p^d (p^d <= 64) with every companion-block matrix action of order | k
  * direct products of the above with cyclic groups, and some permutation/matrix groups
    (S4, A5, SL(2,3), GL(2,3), A4 x C, SL(2,3) x C, binary octahedral via GL(2,3)-like...)
Duplicates (isomorphic copies) are removed only via a cheap invariant, so some remain.
Output per group: 'G name n' line, then n lines of the table (row g: g*h for h=0..n-1),
identity is element 0."""
import sys, itertools
from math import gcd

nmin, nmax = int(sys.argv[1]), int(sys.argv[2])

def from_elements(elems, mul, ident):
    idx = {e: i for i, e in enumerate(elems)}
    # put identity first
    elems = [ident] + [e for e in elems if e != ident]
    idx = {e: i for i, e in enumerate(elems)}
    T = [[idx[mul(x, y)] for y in elems] for x in elems]
    return T

def closure(gens, mul, ident):
    elems = {ident}; frontier = [ident]
    while frontier:
        nf = []
        for x in frontier:
            for g in gens:
                y = mul(x, g)
                if y not in elems:
                    elems.add(y); nf.append(y)
        frontier = nf
        if len(elems) > nmax: return None
    return sorted(elems)

def check_group(T):
    n = len(T)
    if any(T[0][x] != x or T[x][0] != x for x in range(n)): return False
    for row in T:
        if sorted(row) != list(range(n)): return False
    for a in range(n):
        for b in range(n):
            ab = T[a][b]
            for c in range(0, n, max(1, n // 7)):
                if T[ab][c] != T[a][T[b][c]]: return False
    return True

def invariant(T):
    n = len(T)
    def order(x):
        k, y = 1, x
        while y != 0:
            y = T[y][x]; k += 1
        return k
    ords = sorted(order(x) for x in range(n))
    comm = sum(1 for a in range(n) for b in range(n) if T[a][b] == T[b][a])
    sq = len({T[x][x] for x in range(n)})
    return (n, tuple(ords), comm, sq)

out = []
seen = set()
def emit(name, T):
    n = len(T)
    if not (nmin <= n <= nmax): return
    if not check_group(T):
        sys.stderr.write(f"bad group {name}\n"); return
    inv = invariant(T)
    if inv in seen: return
    seen.add(inv); out.append((name, T))

def direct(T1, T2):
    n1, n2 = len(T1), len(T2)
    return [[T1[a1][b1] * n2 + T2[a2][b2] for b1 in range(n1) for b2 in range(n2)]
            for a1 in range(n1) for a2 in range(n2)]

def cyc(c): return [[(i + j) % c for j in range(c)] for i in range(c)]

base = []   # small groups to take products with
# metacyclic
for m in range(1, nmax + 1):
    for k in range(1, nmax // m + 1):
        if m * k > nmax: continue
        for r in range(1, m + 1 if m > 1 else 2):
            r %= max(m, 1)
            if m > 1 and gcd(r, m) != 1: continue
            if m > 1 and pow(r, k, m) != 1 % m: continue
            for s in range(m if m > 1 else 1):
                if m > 1 and (s * (r - 1)) % m != 0: continue
                # need b^k = a^s consistent: a^s fixed by conjugation (ok) ; elements a^i b^j
                def mul(x, y, m=m, k=k, r=r, s=s):
                    (i, j), (u, v) = x, y
                    e = (i + u * pow(r, j, m)) % m if m > 1 else 0
                    jj = j + v
                    if jj >= k:
                        jj -= k; e = (e + s) % m if m > 1 else 0
                    return (e, jj)
                elems = [(i, j) for i in range(m) for j in range(k)]
                T = from_elements(elems, mul, (0, 0))
                if check_group(T):
                    if m * k >= nmin: emit(f"meta(m={m},k={k},r={r},s={s})", T)
                    if m * k <= nmax // 2: base.append((f"meta(m={m},k={k},r={r},s={s})", T))

# Z_p^d x| Z_k
def matmul(A, B, p):
    d = len(A)
    return tuple(tuple(sum(A[i][l] * B[l][j] for l in range(d)) % p for j in range(d)) for i in range(d))
def matvec(A, v, p):
    return tuple(sum(A[i][j] * v[j] for j in range(len(v))) % p for i in range(len(v)))
def companion(coeffs, p):  # monic x^d + c_{d-1}x^{d-1}+...+c0 ; coeffs=[c0..c_{d-1}]
    d = len(coeffs)
    M = [[0] * d for _ in range(d)]
    for i in range(1, d): M[i][i - 1] = 1
    for i in range(d): M[i][d - 1] = (-coeffs[i]) % p
    return M
def blockdiag(blocks):
    d = sum(len(b) for b in blocks); M = [[0] * d for _ in range(d)]; o = 0
    for b in blocks:
        for i in range(len(b)):
            for j in range(len(b)): M[o + i][o + j] = b[i][j]
        o += len(b)
    return tuple(tuple(r) for r in M)
def partitions(d, mx=None):
    if d == 0: yield []; return
    mx = mx or d
    for x in range(min(d, mx), 0, -1):
        for rest in partitions(d - x, x): yield [x] + rest
for p in (2, 3, 5, 7):
    for d in range(1, 7):
        if p ** d > nmax: break
        mats = set()
        for part in partitions(d):
            for polys in itertools.product(*[list(itertools.product(range(p), repeat=b)) for b in part]):
                if any(pl[0] == 0 for pl in polys): continue   # invertible
                mats.add(blockdiag([companion(list(pl), p) for pl in polys]))
        I = tuple(tuple(1 if i == j else 0 for j in range(d)) for i in range(d))
        for M in mats:
            # order of M
            P, o = M, 1
            while P != I:
                P = matmul(P, M, p); o += 1
                if o > nmax: break
            for k in range(o, nmax // (p ** d) + 1, o):
                if k == 1 and M != I: continue
                pw = [I]
                for _ in range(k): pw.append(matmul(pw[-1], M, p))
                def mul(x, y, pw=pw, k=k, p=p):
                    (v, j), (w, l) = x, y
                    Mw = matvec(pw[j], w, p)
                    return (tuple((a + b) % p for a, b in zip(v, Mw)), (j + l) % k)
                elems = [(v, j) for v in itertools.product(range(p), repeat=d) for j in range(k)]
                T = from_elements(elems, mul, (tuple([0] * d), 0))
                emit(f"Z{p}^{d}x|Z{k}", T)
                if len(T) <= nmax // 2: base.append((f"Z{p}^{d}x|Z{k}", T))

# matrix / permutation groups
def permmul(a, b): return tuple(a[x] for x in b)
def permgroup(name, gens, deg):
    ident = tuple(range(deg))
    el = closure([tuple(g) for g in gens], permmul, ident)
    if el is None: return None
    T = from_elements(el, permmul, ident)
    return T
def matgroup(gens, p):
    d = len(gens[0])
    ident = tuple(tuple(1 if i == j else 0 for j in range(d)) for i in range(d))
    el = closure([tuple(tuple(r) for r in g) for g in gens], lambda A, B: matmul(A, B, p), ident)
    if el is None: return None
    return from_elements(el, lambda A, B: matmul(A, B, p), ident)
specials = []
S4 = permgroup("S4", [(1, 2, 3, 0), (1, 0, 2, 3)], 4); specials.append(("S4", S4))
A5 = permgroup("A5", [(1, 2, 3, 4, 0), (1, 2, 0, 3, 4)], 5); specials.append(("A5", A5))
A4 = permgroup("A4", [(1, 2, 0, 3), (1, 0, 3, 2)], 4); specials.append(("A4", A4))
SL23 = matgroup([[[1, 1], [0, 1]], [[1, 0], [1, 1]]], 3); specials.append(("SL(2,3)", SL23))
GL23 = matgroup([[[1, 1], [0, 1]], [[1, 0], [1, 1]], [[2, 0], [0, 1]]], 3); specials.append(("GL(2,3)", GL23))
# binary octahedral: SL(2,3) . 2 inside SL(2,9)? use quaternion-like 2x2 over F_7? skip; CSU(2,3) via GL(2,3) subgroup
S5 = None
for name, T in specials:
    if T is None: continue
    emit(name, T)
    if len(T) <= nmax // 2: base.append((name, T))
# direct products of base groups with cyclic / small groups
for (n1, T1) in list(base):
    for c in range(2, nmax // len(T1) + 1):
        if len(T1) * c >= nmin and len(T1) * c <= nmax:
            emit(f"{n1}xZ{c}", direct(T1, cyc(c)))
smalls = [(nm, T) for nm, T in base if len(T) <= 12]
for (n1, T1) in base:
    for (n2, T2) in smalls:
        if nmin <= len(T1) * len(T2) <= nmax:
            emit(f"{n1}x{n2}", direct(T1, T2))

for name, T in out:
    print(f"G {name} {len(T)}")
    for row in T: print(' '.join(map(str, row)))
from collections import Counter
cnt = Counter(len(T) for _, T in out)
sys.stderr.write("groups per order (distinct invariants): " + ' '.join(f"{k}:{v}" for k, v in sorted(cnt.items())) + "\n")
