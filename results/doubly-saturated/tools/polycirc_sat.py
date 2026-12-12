#!/usr/bin/env python3
"""polycirc_sat.py: SAT + CEGAR search for doubly saturated R(3,t)-good graphs that are
k-block-circulant: vertex set {0..k-1} x Z_m, (i,a)~(j,b) iff b-a in C_ij, C_ji = -C_ij,
C_ii symmetric, 0 not in C_ii.  (Graphs with a semiregular automorphism with k orbits.)

usage: polycirc_sat.py t k m [--maxdeg D] [--mindeg D] [--timeout S] [--all] [--regular]

Encoding (exact, except alpha which is lazy):
  * triangle-free, maximal triangle-free (each non-edge has a common neighbour)
  * per-orbit degree <= t-1 (necessary since alpha >= max degree for triangle-free graphs)
  * edge-criticality: for each potential edge class (i,0)-(j,d), if present there are
    t-2 further vertices, nonadjacent to both ends and pairwise nonadjacent
  * alpha <= t-1: CEGAR - each independent t-set found yields the clause "some pair of it
    is an edge" (translation invariant, so it kills the whole Z_m-orbit of that set).
"""
import sys, os, time, ctypes, argparse, itertools
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

ap = argparse.ArgumentParser()
ap.add_argument('t', type=int); ap.add_argument('k', type=int); ap.add_argument('m', type=int)
ap.add_argument('--maxdeg', type=int, default=None)
ap.add_argument('--mindeg', type=int, default=None)
ap.add_argument('--timeout', type=float, default=3600)
ap.add_argument('--all', action='store_true')
ap.add_argument('--regular', action='store_true', help='all orbits same degree = maxdeg')
ap.add_argument('--out', default=None)
ap.add_argument('--pentagon', action='store_true', help='m=5, C_ii={1,4}, |C_ij|=1 for i<j')
ap.add_argument('--cii', default=None, help='comma list: fixed C_ii distances for every orbit')
args = ap.parse_args()
t, k, m = args.t, args.k, args.m
n = k * m
maxdeg = args.maxdeg if args.maxdeg is not None else t - 1

lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'libmis.dylib'))
lib.find_indep.restype = ctypes.c_int
lib.find_indep_in.restype = ctypes.c_int

pool = IDPool()
def evar(i, j, d):
    d %= m
    if i > j: i, j, d = j, i, (-d) % m
    if i == j:
        if d == 0: return None
        d = min(d, m - d)
    return pool.id(('e', i, j, d))
def lit(i, j, d):
    return evar(i, j, d)

S = Cadical153()
nclauses = 0
def add(c):
    global nclauses
    S.add_clause(c); nclauses += 1

V = [(i, a) for i in range(k) for a in range(m)]
idx = {v: x for x, v in enumerate(V)}
def adjlit(u, v):
    (i, a), (j, b) = u, v
    if u == v: return None
    return lit(i, j, b - a)

# edge classes (slots): canonical representatives (i,0)-(j,d)
slots = []
for i in range(k):
    for j in range(i, k):
        for d in range(m):
            if i == j and (d == 0 or d > m - d): continue
            slots.append((i, j, d))
for (i, j, d) in slots: evar(i, j, d)

# triangle-free: (i,0),(j,b),(l,c)
seen = set()
for i in range(k):
    for j in range(k):
        for l in range(k):
            for b in range(m):
                for c in range(m):
                    x, y, z = (i, 0), (j, b), (l, c)
                    if x == y or y == z or x == z: continue
                    cl = tuple(sorted({-lit(i, j, b), -lit(j, l, c - b), -lit(i, l, c)}))
                    if len(cl) < 3 or cl in seen: continue
                    seen.add(cl); add(list(cl))
# a 'clause' with repeated var would mean a triangle forced by symmetry, e.g. e and -e same var:
# those cases (len<3) mean the three literals are not distinct vars: then any graph with that
# edge class has a triangle.  Handle explicitly:
for i in range(k):
    for j in range(k):
        for l in range(k):
            for b in range(m):
                for c in range(m):
                    x, y, z = (i, 0), (j, b), (l, c)
                    if x == y or y == z or x == z: continue
                    lits = {-lit(i, j, b), -lit(j, l, c - b), -lit(i, l, c)}
                    if len(lits) < 3: add(sorted(lits))

# maximality: non-edge (i,0),(j,d) has common neighbour (l,c)
for (i, j, d) in slots:
    e = lit(i, j, d)
    zs = []
    for l in range(k):
        for c in range(m):
            w = (l, c)
            if w == (i, 0) or w == (j, d): continue
            a1, a2 = lit(i, l, c), lit(l, j, d - c)
            z = pool.id(('z', i, j, d, l, c))
            add([-z, a1]); add([-z, a2]); zs.append(z)
    add([e] + zs)

# degree bounds per orbit
def nbr_lits(i):
    L = []
    for j in range(k):
        for d in range(m):
            if i == j and d == 0: continue
            L.append(lit(i, j, d))
    return L
for i in range(k):
    L = nbr_lits(i)
    enc = CardEnc.atmost(lits=L, bound=maxdeg, vpool=pool, encoding=EncType.seqcounter)
    for c in enc.clauses: add(c)
    lo = args.mindeg if args.mindeg is not None else (maxdeg if args.regular else None)
    if lo:
        enc = CardEnc.atleast(lits=L, bound=lo, vpool=pool, encoding=EncType.seqcounter)
        for c in enc.clauses: add(c)

# edge-criticality
for (i, j, d) in slots:
    e = lit(i, j, d)
    u, v = (i, 0), (j, d % m)
    ps = []
    pv = {}
    for w in V:
        if w == u or w == v: continue
        p = pool.id(('p', i, j, d, w))
        pv[w] = p; ps.append(p)
        add([-p, -adjlit(u, w)]); add([-p, -adjlit(v, w)])
    W = list(pv.keys())
    for x in range(len(W)):
        for y in range(x + 1, len(W)):
            add([-pv[W[x]], -pv[W[y]], -adjlit(W[x], W[y])])
    enc = CardEnc.atleast(lits=ps + [-e] * (t - 2), bound=t - 2, vpool=pool, encoding=EncType.seqcounter)
    for c in enc.clauses: add(c)

# symmetry breaking: shifting orbit j (j>=1) independently lets us assume 0 in C_0j when C_0j != {}
for j in range(1, k):
    # (C_0j empty) or (0 in C_0j): for each d!=0: e(0,j,d) -> e(0,j,0)
    for d in range(1, m):
        add([-lit(0, j, d), lit(0, j, 0)])
add([lit(*s) for s in slots])
if args.cii is not None:
    fixed = {int(x) % m for x in args.cii.split(',') if x}
    fixed |= {(-x) % m for x in fixed}
    for i in range(k):
        for d in range(1, m):
            add([lit(i, i, d)] if d in fixed else [-lit(i, i, d)])
if args.pentagon:
    for i in range(k):
        for d in range(1, m):
            add([lit(i, i, d)] if d in (1, m - 1) else [-lit(i, i, d)])
    for i in range(k):
        for j in range(i + 1, k):
            L = [lit(i, j, d) for d in range(m)]
            for c in CardEnc.equals(lits=L, bound=1, vpool=pool, encoding=EncType.pairwise).clauses: add(c)

print(f"t={t} k={k} m={m} n={n} vars={pool.top} clauses={nclauses}", flush=True)

def build(model):
    ms = set(x for x in model if x > 0)
    A = (ctypes.c_ubyte * (n * n))()
    for x in range(n):
        for y in range(n):
            if x != y:
                l = adjlit(V[x], V[y])
                A[x * n + y] = 1 if l in ms else 0
    return A, ms

t0 = time.time(); it = 0; found = 0
out = (ctypes.c_int * n)()
while True:
    if time.time() - t0 > args.timeout:
        print(f"TIMEOUT after {it} iterations", flush=True); break
    ok = S.solve()
    if not ok:
        print(f"UNSAT after {it} iterations, {time.time()-t0:.1f}s (k={k} m={m} t={t} maxdeg={maxdeg})", flush=True)
        break
    it += 1
    A, ms = build(S.get_model())
    a = lib.find_indep(n, A, t, out)
    if a >= t:
        sets = [[out[x] for x in range(t)]]
        mask = (ctypes.c_ubyte * n)()
        for v0 in list(sets[0]):
            for x in range(n): mask[x] = 1
            mask[v0] = 0
            if lib.find_indep_in(n, A, mask, t, out) >= t:
                sets.append([out[x] for x in range(t)])
        added = set()
        for Ix in sets:
            I = [V[x] for x in Ix]
            cl = tuple(sorted({adjlit(I[x], I[y]) for x in range(t) for y in range(x + 1, t)}))
            if cl not in added:
                added.add(cl); add(list(cl))
        if it % 200 == 0:
            print(f"  it={it} {time.time()-t0:.0f}s clauses={nclauses}", flush=True)
        continue
    al = lib.find_indep(n, A, 0, out)
    found += 1
    conn = {}
    for (i, j, d) in slots:
        if lit(i, j, d) in ms: conn.setdefault((i, j), []).append(d)
    desc = ' '.join(f"C{i}{j}={sorted(v)}" for (i, j), v in sorted(conn.items()))
    print(f"FOUND alpha={al} t={t} k={k} m={m} n={n}: {desc}", flush=True)
    edges = [(x, y) for x in range(n) for y in range(x + 1, n) if A[x * n + y]]
    if args.out:
        with open(f"{args.out}_{found}.edges", 'w') as f:
            f.write(f"{n} {len(edges)}\n")
            for x, y in edges: f.write(f"{x} {y}\n")
    if not args.all: break
    add([-lit(*s) if lit(*s) in ms else lit(*s) for s in slots])
