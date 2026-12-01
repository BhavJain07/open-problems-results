#!/usr/bin/env python3
"""Construct candidate locally-Petersen graphs:
 - K(7,2) (21 vertices)
 - Conway-Smith graph (63): connected 3-fold cover of K(7,2) with triangles lifting to triangles
 - Doro graph (65): from Baer sublines PG(1,5) in PG(1,25)
Writes edge lists to graphs/*.edges and prints basic invariants."""
import itertools, os, sys, random
from collections import deque
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'graphs')
os.makedirs(OUT, exist_ok=True)

def write(name, n, edges):
    with open(os.path.join(OUT, name + '.edges'), 'w') as f:
        f.write('%d %d\n' % (n, len(edges)))
        for u, v in sorted(edges): f.write('%d %d\n' % (u, v))

def adjsets(n, edges):
    A = [set() for _ in range(n)]
    for u, v in edges: A[u].add(v); A[v].add(u)
    return A

def intersection_array(A):
    n = len(A); res = None
    for s in range(n):
        dist = [-1]*n; dist[s] = 0; dq = deque([s])
        while dq:
            u = dq.popleft()
            for w in A[u]:
                if dist[w] < 0: dist[w] = dist[u]+1; dq.append(w)
        D = max(dist)
        b = {}; c = {}
        for v in range(n):
            i = dist[v]
            bi = sum(1 for w in A[v] if dist[w] == i+1); ci = sum(1 for w in A[v] if dist[w] == i-1)
            if b.setdefault(i, bi) != bi or c.setdefault(i, ci) != ci: return None
        arr = (tuple(b[i] for i in range(D)), tuple(c[i] for i in range(1, D+1)))
        if res is None: res = arr
        elif res != arr: return None
    return res

def is_locally_petersen(A):
    for u in range(len(A)):
        N = sorted(A[u])
        if len(N) != 10: return False
        loc = {x: A[x] & A[u] for x in N}
        if any(len(loc[x]) != 3 for x in N): return False
        # girth 5 check: triangle-free, no 4-cycles (two vertices sharing >1 nbr in link)
        for x, y in itertools.combinations(N, 2):
            cm = loc[x] & loc[y]
            if len(cm) > (0 if y in loc[x] else 1): return False
    return True

# ---------- K(7,2)
pairs = [frozenset(p) for p in itertools.combinations(range(7), 2)]
idx = {p: i for i, p in enumerate(pairs)}
K72 = [(i, j) for i in range(21) for j in range(i+1, 21) if not (pairs[i] & pairs[j])]
write('K72', 21, K72)

# ---------- Conway-Smith: Z3-voltage on K(7,2) with all triangles of net voltage 0, not a coboundary
def gf3_solve_nullspace(rows, ncols):
    # rows: list of dict col->coef mod 3 ; return basis of nullspace
    M = [[0]*ncols for _ in rows]
    for r, d in enumerate(rows):
        for c, v in d.items(): M[r][c] = (M[r][c] + v) % 3
    piv = []; r = 0
    for c in range(ncols):
        p = next((i for i in range(r, len(M)) if M[i][c]), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        inv = 1 if M[r][c] == 1 else 2
        M[r] = [(x*inv) % 3 for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c]:
                f = M[i][c]; M[i] = [(a - f*b) % 3 for a, b in zip(M[i], M[r])]
        piv.append(c); r += 1
    free = [c for c in range(ncols) if c not in piv]
    basis = []
    for fc in free:
        v = [0]*ncols; v[fc] = 1
        for i, pc in enumerate(piv): v[pc] = (-M[i][fc]) % 3
        basis.append(v)
    return basis, len(piv)

E = K72; eidx = {e: k for k, e in enumerate(E)}
def ev(x, y):  # signed index
    return (eidx[(x, y)], 1) if x < y else (eidx[(y, x)], -1)
A72 = adjsets(21, E)
tris = [(x, y, z) for x, y, z in itertools.combinations(range(21), 3) if y in A72[x] and z in A72[x] and z in A72[y]]
rows = []
for x, y, z in tris:
    d = {}
    for (a, b) in ((x, y), (y, z), (z, x)):
        k, s = ev(a, b); d[k] = (d.get(k, 0) + s) % 3
    rows.append(d)
null, rank = gf3_solve_nullspace(rows, len(E))
print('K(7,2): edges %d triangles %d  dim cocycles %d (coboundaries 20)' % (len(E), len(tris), len(null)))
def cover(volt):
    n = 63; edges = set()
    for k, (x, y) in enumerate(E):
        for i in range(3):
            u, v = 3*x + i, 3*y + (i + volt[k]) % 3
            edges.add((min(u, v), max(u, v)))
    return n, sorted(edges)
def connected(n, edges):
    A = adjsets(n, edges); seen = {0}; st = [0]
    while st:
        u = st.pop()
        for w in A[u]:
            if w not in seen: seen.add(w); st.append(w)
    return len(seen) == n
found = None
for vec in null:
    n, ed = cover(vec)
    if connected(n, ed): found = (n, ed); break
if found is None:
    rnd = random.Random(1)
    for _ in range(200):
        vec = [sum(rnd.randrange(3)*b[k] for b in null) % 3 for k in range(len(E))]
        n, ed = cover(vec)
        if connected(n, ed): found = (n, ed); break
if found:
    write('ConwaySmith', *found)

# ---------- Doro: sublines of PG(1,25)
# GF(25) = GF(5)[w]/(w^2 - w - 3)?? find an irreducible x^2 + a x + b
def find_irr():
    for a in range(5):
        for b in range(1, 5):
            if all((x*x + a*x + b) % 5 for x in range(5)): return a, b
a_, b_ = find_irr()
F = [(i, j) for i in range(5) for j in range(5)]  # i + j w
def add(x, y): return ((x[0]+y[0]) % 5, (x[1]+y[1]) % 5)
def neg(x): return ((-x[0]) % 5, (-x[1]) % 5)
def mul(x, y):
    # (p + q w)(r + s w) = pr + (ps+qr) w + qs w^2, w^2 = -a w - b
    p, q = x; r, s = y
    c0 = p*r - q*s*b_; c1 = p*s + q*r - q*s*a_
    return (c0 % 5, c1 % 5)
ZERO, ONE = (0, 0), (1, 0)
INV = {x: next(y for y in F if mul(x, y) == ONE) for x in F if x != ZERO}
INF = 'inf'
PTS = F + [INF]
def mobius(m, z):
    a, b, c, d = m
    if z == INF:
        return INF if c == ZERO else mul(a, INV[c])
    num = add(mul(a, z), b); den = add(mul(c, z), d)
    if den == ZERO: return INF
    return mul(num, INV[den])
base = frozenset([(i, 0) for i in range(5)] + [INF])
sublines = set()
for a in F:
    for b in F:
        for c in F:
            for d in F:
                if add(mul(a, d), neg(mul(b, c))) == ZERO: continue
                sublines.add(frozenset(mobius((a, b, c, d), z) for z in base))
sublines = sorted(sublines, key=lambda s: sorted(map(str, s)))
print('sublines:', len(sublines))
# split into PSL(2,25)-orbits: generated by z->z+1, z->z+w, z->x^2 z (squares), z->-1/z
sq = sorted({mul(x, x) for x in F if x != ZERO})
gens = [(ONE, (1, 0), ZERO, ONE), (ONE, (0, 1), ZERO, ONE), (neg(ZERO), neg(ONE), ONE, ZERO)] + [(s, ZERO, ZERO, ONE) for s in sq]
sid = {s: i for i, s in enumerate(sublines)}
orb = [-1]*len(sublines); k = 0
for s0 in range(len(sublines)):
    if orb[s0] >= 0: continue
    orb[s0] = k; st = [s0]
    while st:
        s = st.pop()
        for g in gens:
            t = sid[frozenset(mobius(g, z) for z in sublines[s])]
            if orb[t] < 0: orb[t] = k; st.append(t)
    k += 1
print('PSL orbits sizes:', [orb.count(i) for i in range(k)])
O = [s for s in range(len(sublines)) if orb[s] == 0]
for kint in (0, 1, 2):
    for which in range(k):
        O = [s for s in range(len(sublines)) if orb[s] == which]
        ed = [(i, j) for i in range(len(O)) for j in range(i+1, len(O)) if len(sublines[O[i]] & sublines[O[j]]) == kint]
        A = adjsets(len(O), ed)
        degs = {len(x) for x in A}
        if degs == {10}:
            ia = intersection_array(A)
            print('orbit', which, '|meet|=%d' % kint, 'deg', degs, 'IA', ia, 'locPetersen', is_locally_petersen(A))
            if is_locally_petersen(A): write('Doro', len(O), ed)
        else:
            print('orbit', which, '|meet|=%d' % kint, 'degrees', sorted(degs)[:5])

for name in ('K72', 'ConwaySmith', 'Doro'):
    p = os.path.join(OUT, name + '.edges')
    if not os.path.exists(p): print(name, 'not built'); continue
    with open(p) as f:
        n, m = map(int, f.readline().split()); ed = [tuple(map(int, l.split())) for l in f]
    A = adjsets(n, ed)
    print(name, 'n', n, 'm', m, 'IA', intersection_array(A), 'locally Petersen', is_locally_petersen(A))
