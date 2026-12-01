"""Generate targeted families of 12-vertex underlying graphs for target12.c."""
import itertools, sys
N = 12
out = []
def emit(name, E, n=N):
    adj = [0]*n
    for a, b in E:
        if a != b: adj[a] |= 1 << b; adj[b] |= 1 << a
    out.append((name, adj))
def circ_edges(r, S, off=0):
    return [(off+i, off+(i+s) % r) for i in range(r) for s in S]
def circ_sets(r):
    half = list(range(1, r//2 + 1))
    for t in range(1 << len(half)):
        yield [half[i] for i in range(len(half)) if t >> i & 1]
# 1. circulants on Z12
for S in circ_sets(12): emit(f"circ12_{S}".replace(" ", ""), circ_edges(12, S))
# 2. Cayley graphs of groups of order 12, given as permutation groups via regular representation
def closure(gens):
    idt = tuple(range(12)); G = {idt}; frontier = [idt]
    while frontier:
        nf = []
        for g in frontier:
            for h in gens:
                x = tuple(h[g[i]] for i in range(12))
                if x not in G: G.add(x); nf.append(x)
        frontier = nf
    return sorted(G)
def regular(elems, mul):
    idx = {e: i for i, e in enumerate(elems)}
    return [tuple(idx[mul(e, g)] for e in elems) for g in elems]  # right mult perms
groups = {}
# Z2 x Z6
el = [(a, b) for a in range(2) for b in range(6)]
groups["Z2xZ6"] = (el, lambda x, y: ((x[0]+y[0]) % 2, (x[1]+y[1]) % 6), lambda x: ((-x[0]) % 2, (-x[1]) % 6))
# D6: (r,s) r in Z6, s in {0,1}; (r1,s1)(r2,s2) = (r1 + (-1)^s1 r2, s1+s2)
el = [(r, s) for r in range(6) for s in range(2)]
groups["D6"] = (el, lambda x, y: ((x[0] + (y[0] if x[1] == 0 else -y[0])) % 6, (x[1]+y[1]) % 2),
                lambda x: (((-x[0]) % 6, 0) if x[1] == 0 else x))
# A4: even permutations of 4
el = [p for p in itertools.permutations(range(4)) if sum(1 for i in range(4) for j in range(i+1, 4) if p[i] > p[j]) % 2 == 0]
groups["A4"] = (el, lambda x, y: tuple(x[y[i]] for i in range(4)), lambda x: tuple(sorted(range(4), key=lambda i: x[i])))
# Dic3 = Z3 x| Z4: (a,b) a in Z3, b in Z4; (a1,b1)(a2,b2) = (a1 + (-1)^b1 a2, b1+b2)
el = [(a, b) for a in range(3) for b in range(4)]
def dmul(x, y): return ((x[0] + (y[0] if x[1] % 2 == 0 else -y[0])) % 3, (x[1]+y[1]) % 4)
def dinv(x):
    for y in el:
        if dmul(x, y) == (0, 0): return y
groups["Dic3"] = (el, dmul, dinv)
for gname, (el, mul, inv) in groups.items():
    e0 = [x for x in el if all(mul(x, y) == y for y in el)][0]
    nonid = [x for x in el if x != e0]
    classes = []; seen = set()
    for x in nonid:
        if x in seen: continue
        c = {x, inv(x)}; seen |= c; classes.append(sorted(c))
    idx = {e: i for i, e in enumerate(el)}
    for t in range(1, 1 << len(classes)):
        S = [y for i, c in enumerate(classes) if t >> i & 1 for y in c]
        E = [(idx[g], idx[mul(g, s)]) for g in el for s in S]
        emit(f"cay_{gname}_{t}", E)
# 3. Z_r circulant + extra vertices (extras: empty or complete; attached to all or none)
for r in (8, 9, 10, 11):
    x = N - r
    for S in circ_sets(r):
        if not S: continue
        for comp in (0, 1):
            for att in range(1 << x):
                E = circ_edges(r, S)
                ex = list(range(r, N))
                if comp: E += [(a, b) for a, b in itertools.combinations(ex, 2)]
                for i, v in enumerate(ex):
                    if att >> i & 1: E += [(v, u) for u in range(r)]
                emit(f"circ{r}_{S}_K{comp}_att{att}".replace(" ", ""), E)
# 4. unions / joins of two circulants
for a in range(4, 9):
    b = N - a
    for S in circ_sets(a):
        for T in circ_sets(b):
            for join in (0, 1):
                E = circ_edges(a, S) + circ_edges(b, T, a)
                if join: E += [(i, j) for i in range(a) for j in range(a, N)]
                emit(f"U{a}_{S}_{b}_{T}_j{join}".replace(" ", ""), E)
# 5. lexicographic products X[Y] for small X, Y (all graphs up to iso, brute force) and Cartesian
def allgraphs(n):
    pairs = list(itertools.combinations(range(n), 2)); perms = list(itertools.permutations(range(n)))
    seen = set(); res = []
    for bits in range(1 << len(pairs)):
        E = [pairs[t] for t in range(len(pairs)) if bits >> t & 1]
        c = min(tuple(sorted(tuple(sorted((p[u], p[v]))) for u, v in E)) for p in perms)
        if c not in seen: seen.add(c); res.append(E)
    return res
gs = {k: allgraphs(k) for k in (2, 3, 4, 6)}
for a, b in ((2, 6), (6, 2), (3, 4), (4, 3)):
    for i, X in enumerate(gs[a]):
        Xs = set(X)
        for j, Y in enumerate(gs[b]):
            Ys = set(Y); E = []
            for u, v in itertools.combinations(range(N), 2):
                xu, yu, xv, yv = u // b, u % b, v // b, v % b
                if (min(xu, xv), max(xu, xv)) in Xs or (xu == xv and (min(yu, yv), max(yu, yv)) in Ys):
                    E.append((u, v))
            emit(f"lex{a}_{i}[{b}_{j}]", E)
            E = []
            for u, v in itertools.combinations(range(N), 2):
                xu, yu, xv, yv = u // b, u % b, v // b, v % b
                if (xu == xv and (min(yu, yv), max(yu, yv)) in Ys) or (yu == yv and (min(xu, xv), max(xu, xv)) in Xs):
                    E.append((u, v))
            emit(f"cart{a}_{i}x{b}_{j}", E)
for name, adj in out:
    print(N, name, *adj)
