"""Independent brute-force conjugacy-class counts (auditor; written without reading ../src).
Groups G = A x| <g>, A = Z^d / L (L given by an integer basis, reduced via HNF), g acting by an
integer matrix M preserving L, g of order n. Classes found by union-find closure under
conjugation by a generating set. No class-number formula is used."""
import itertools, math, random, sys
from sympy import isprime, divisors, Matrix

class Lat:
    """Z^d / L with canonical reps, L full rank, basis rows B (d x d)."""
    def __init__(self, B):
        d = len(B)
        # compute upper-triangular HNF (rows) by simple integer row reduction
        R = [list(r) for r in B]
        for c in range(d):
            # gcd-reduce column c among rows c..d-1
            while True:
                nz = [i for i in range(c, d) if R[i][c] != 0]
                piv = min(nz, key=lambda i: abs(R[i][c]))
                R[c], R[piv] = R[piv], R[c]
                done = True
                for i in range(c+1, d):
                    if R[i][c]:
                        q = R[i][c] // R[c][c]
                        R[i] = [x - q*y for x, y in zip(R[i], R[c])]
                        if R[i][c]: done = False
                if done: break
            if R[c][c] < 0: R[c] = [-x for x in R[c]]
        self.R = R; self.d = d
        self.order = math.prod(R[i][i] for i in range(d))
    def red(self, v):
        v = list(v)
        for c in range(self.d):
            q = v[c] // self.R[c][c]
            if q: v = [x - q*y for x, y in zip(v, self.R[c])]
        return tuple(v)
    def elems(self):
        for t in itertools.product(*[range(self.R[i][i]) for i in range(self.d)]):
            yield self.red(t)

def matvec(M, v): return tuple(sum(M[i][j]*v[j] for j in range(len(v))) for i in range(len(M)))
def matmul(A, B): return [[sum(A[i][k]*B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]

def semidirect_k(B, M, n, extra_cyclic=1):
    """k(A x| C_n) x C_s computed by brute force (s = extra_cyclic)."""
    L = Lat(B); d = L.d
    pw = [[[int(i == j) for j in range(d)] for i in range(d)]]
    for _ in range(n): pw.append(matmul(M, pw[-1]))
    I = [[int(i == j) for j in range(d)] for i in range(d)]
    # check M^n = I mod L and M preserves L
    for i in range(d):
        assert L.red([pw[n][i][j]*0 for j in range(d)]) is not None
    for e in [tuple(int(i == j) for j in range(d)) for i in range(d)]:
        assert L.red(matvec(pw[n], e)) == L.red(e), "M^n != I on A"
    for r in B: assert L.red(matvec(M, r)) == tuple([0]*d), "M does not preserve L"
    els = [(a, h, c) for a in L.elems() for h in range(n) for c in range(extra_cyclic)]
    idx = {e: i for i, e in enumerate(els)}
    def mul(x, y):
        a, h, c = x; b, k, e = y
        return (L.red(tuple(p+q for p, q in zip(a, matvec(pw[h], b)))), (h+k) % n, (c+e) % extra_cyclic)
    def inv(x):
        a, h, c = x; hi = (-h) % n
        return (L.red(tuple(-q for q in matvec(pw[hi], a))), hi, (-c) % extra_cyclic)
    zero = tuple([0]*d)
    gens = [(L.red(tuple(int(i == j) for j in range(d))), 0, 0) for i in range(d)] + [(zero, 1 % n, 0)]
    if extra_cyclic > 1: gens.append((zero, 0, 1))
    par = list(range(len(els)))
    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    for x in els:
        for g in gens:
            y = mul(mul(g, x), inv(g))
            a, b = find(idx[x]), find(idx[y])
            if a != b: par[a] = b
    nonab = any(mul(x, y) != mul(y, x) for x in gens for y in gens)
    return len({find(i) for i in range(len(els))}), len(els), nonab

def cyc(P, n):
    """C_P x| C_n, generator multiplication by an element of order n mod P."""
    g = next(x for x in range(2, P) if pow(x, (P-1)//1, P) == 1 and all(pow(x, (P-1)//q, P) != 1 for q in set(primefac(P-1))))
    r = pow(g, (P-1)//n, P)
    return semidirect_k([[P]], [[r]], n)

def primefac(m):
    f = []; p = 2
    while p*p <= m:
        while m % p == 0: f.append(p); m //= p
        p += 1
    if m > 1: f.append(m)
    return f

def eisen(x, y):
    """A = Z[w]/(x + y w), w^2 = -1 - w, basis (1, w); C_3 acting by multiplication by w."""
    B = [[x, y], [-y, x - y]]           # alpha, alpha*w
    M = [[0, -1], [1, -1]]               # columns: w*1 = w, w*w = -1 - w
    return semidirect_k(B, M, 3)

fails = 0; tests = 0
# 1. Frobenius groups C_P x| C_n, n odd >= 3, n | P-1
for P in [7, 13, 19, 31, 37, 43, 61, 73, 79, 97, 103, 109, 127, 151, 157, 181, 211, 271]:
    for n in divisors(P-1):
        if n % 2 == 1 and n >= 3:
            k, order, nonab = cyc(P, n)
            exp = n + (P-1)//n
            tests += 1
            if k != exp or not nonab or order % 2 == 0:
                fails += 1; print("FAIL frob", P, n, k, exp, nonab, order)
print("frobenius tests", tests, "fails", fails)
# 2. Norm-form family: t = F(u,v) = 3u^2+3uv+3v^2+2u+v+3; x = 3u+1, y = 3v.
#    Norm of x + y w (w^2+w+1=0) is x^2 - xy + y^2; writeup uses x^2+xy+y^2 (y -> -y).
cnt = 0
for u in range(-4, 5):
    for v in range(-4, 5):
        t = 3*u*u + 3*u*v + 3*v*v + 2*u + v + 3
        if t < 5: continue
        x, y = 3*u + 1, -3*v
        N = x*x - x*y + y*y
        assert N == 3*t - 8
        if 3*N > 6000: continue
        k, order, nonab = eisen(x, y)
        cnt += 1
        if k != t or not nonab:
            fails += 1; print("FAIL eisen", u, v, t, k, nonab, order)
        if order % 2 == 0:
            print("note: F(%d,%d)=%d is even -> group has even order (k=%d still = t); only odd t usable" % (u, v, t, k))
print("norm-form tests", cnt, "fails", fails)
# 3. arbitrary Eisenstein alpha with N coprime to 3 (incl. composite, non-cyclic A)
cnt = 0
for x in range(-12, 13):
    for y in range(-12, 13):
        N = x*x - x*y + y*y
        if N <= 1 or N % 3 == 0 or N % 2 == 0 or 3*N > 4000: continue
        k, order, nonab = eisen(x, y)
        cnt += 1
        if 3*k != N + 8:
            fails += 1; print("FAIL eisen-gen", x, y, N, k)
print("general Eisenstein tests", cnt, "fails", fails)
# (Z/r)^2 diag check: alpha = r (non-cyclic A = (Z/r)^2)
for r in [5, 7, 11, 13, 17]:
    k, order, nonab = eisen(r, 0); print("alpha=r", r, "k", k, "(r^2+8)/3 =", (r*r+8)/3)
# 4. small cases + direct product with C_s
k, o, na = semidirect_k([[19]], [[7]], 3); print("C19 x| C3: k", k, "order", o, "nonab", na)
for s in [3, 5, 9]:
    k, o, na = semidirect_k([[19]], [[7]], 3, extra_cyclic=s); print("C19x|C3 x C%d: k" % s, k, "expected", 9*s, "order", o)
for t in [5, 7, 11, 13]:
    ws = [n for n in range(3, t, 2) if isprime(n*(t-n)+1)]
    print("t", t, "witness n", ws, [cyc(n*(t-n)+1, n)[0] for n in ws])
print("TOTAL FAILS", fails)
