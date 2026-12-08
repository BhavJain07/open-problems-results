"""Sanity check of the injectivity theorem (distinct rule parameters modulo
scaling give GL-inequivalent orders for n >= 3) for q = 4, 5.
Draw random rules X together with single-parameter perturbations X' of X
(translate or swap in one prec_C, swap mu_C, flip one sign, move the zero
slot, merge/split classes); for each pair compare the GL-canonical forms of
the two rule orders on F_q^3.  Equal canonical forms must only occur when X'
is a scalar relabelling of X.   Usage: injcheck.py q n trials seed"""
import sys, random, itertools
q = int(sys.argv[1]); n = int(sys.argv[2]); T = int(sys.argv[3]); random.seed(int(sys.argv[4]))
if q == 4:
    A = [[a ^ b for b in range(4)] for a in range(4)]
    lg = {1: 0, 2: 1, 3: 2}; ex = [1, 2, 3]
    M = [[0 if a == 0 or b == 0 else ex[(lg[a] + lg[b]) % 3] for b in range(4)] for a in range(4)]
else:
    A = [[(a + b) % q for b in range(q)] for a in range(q)]; M = [[(a * b) % q for b in range(q)] for a in range(q)]
inv = {a: b for a in range(1, q) for b in range(1, q) if M[a][b] == 1}
N = q ** n
V = [tuple((x // q ** i) % q for i in range(n)) for x in range(N)]
enc = lambda v: sum(c * q ** i for i, c in enumerate(v))
vadd = lambda u, v: tuple(A[a][b] for a, b in zip(u, v))
vmul = lambda c, v: tuple(M[c][a] for a in v)
units = list(range(1, q))

def canon(order):
    basis = []; coords = {tuple([0] * n): ()}
    for x in order:
        if x not in coords:
            basis.append(x); new = {}
            for s, cs in coords.items():
                cs = cs + (0,) * (len(basis) - 1 - len(cs))
                for a in range(q): new[vadd(s, vmul(a, x))] = cs + (a,)
            coords = new
    return tuple(enc(coords[x]) for x in order)

def random_rule():
    u = units[:]; random.shuffle(u)
    def opart(lst):
        parts = []
        for x in lst:
            if parts and random.random() < 0.5: parts[-1].append(x)
            else: parts.append([x])
        return parts
    supers = []
    for S in opart(u):
        classes = []
        for C in opart(S):
            pr = list(range(q)); random.shuffle(pr); mu = C[:]; random.shuffle(mu)
            classes.append([C, pr, mu])
        supers.append([S, random.choice((1, -1)), classes])
    return [supers, random.randrange(len(supers) + 1)]

def build(rule):
    supers, z = rule; info = {}
    for si, (S, eps, classes) in enumerate(supers):
        for ci, (C, pr, mu) in enumerate(classes):
            for l in C: info[l] = (si, eps, ci, pr, mu)
    def key(v):
        k = max(i for i in range(n) if v[i]); l = v[k]; si, eps, ci, pr, mu = info[l]; il = inv[l]
        return (si, eps * k, ci) + tuple(pr.index(M[v[j]][il]) for j in range(k - 1, -1, -1)) + (mu.index(l),)
    nz = sorted((v for v in V if any(v)), key=key)
    cut = sum(1 for v in nz if info[v[max(i for i in range(n) if v[i])]][0] < z)
    return nz[:cut] + [tuple([0] * n)] + nz[cut:]

def normal(rule):
    """canonical serialisation of the parameter set modulo scaling"""
    best = None
    for a in units:
        supers, z = rule
        s = (z, tuple((eps, tuple((tuple(sorted(M[a][l] for l in C)), tuple(pr), tuple(M[a][l] for l in mu))
                                   for C, pr, mu in classes)) for S, eps, classes in supers))
        best = s if best is None or s < best else best
    return best

def perturb(rule):
    import copy
    r = copy.deepcopy(rule); supers, z = r
    kind = random.randrange(6)
    S = random.choice(supers); C = random.choice(S[2])
    if kind == 0:   # translate prec_C
        t = random.randrange(1, q); C[1] = [A[x][t] for x in C[1]]
    elif kind == 1:  # swap two entries of prec_C
        i, j = random.sample(range(q), 2); C[1][i], C[1][j] = C[1][j], C[1][i]
    elif kind == 2 and len(C[2]) > 1:
        i, j = random.sample(range(len(C[2])), 2); C[2][i], C[2][j] = C[2][j], C[2][i]
    elif kind == 3:
        S[1] = -S[1]
    elif kind == 4:
        r[1] = random.randrange(len(supers) + 1)
    elif kind == 5 and len(S[2]) > 1:  # merge two adjacent classes
        i = random.randrange(len(S[2]) - 1)
        a, b = S[2][i], S[2][i + 1]
        S[2][i:i + 2] = [[a[0] + b[0], a[1], a[2] + b[2]]]
    return r

bad = 0; same = 0; tested = 0
for t in range(T):
    X = random_rule(); Y = perturb(X)
    eqp = normal(X) == normal(Y); eqo = canon(build(X)) == canon(build(Y))
    tested += 1; same += eqp
    if eqo != eqp:
        bad += 1; print('MISMATCH', X, Y, eqp, eqo)
print(f'q={q} n={n}: {tested} pairs, {same} equal modulo scaling, {bad} mismatches')
