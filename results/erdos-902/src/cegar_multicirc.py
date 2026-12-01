#!/usr/bin/env python3
"""CEGAR SAT search for Z_m-invariant ("multicirculant") tournaments with property S_4.

Vertices: (i, x), orbit i in [0,k), x in Z_m (m odd), index i*m + x; optionally one fixed
point INF (index k*m) on which Z_m acts trivially.  Z_m acts by x -> x+1 on every orbit.
Every Z_m-invariant tournament of this shape is parameterised by
  * internal orbit i, d in 1..(m-1)/2:  var true  <=> (i,x) -> (i,x+d)
  * cross i<j, s in Z_m:                var true  <=> (i,x) -> (j,x+s)
  * fixed point, orbit i:               var true  <=> INF -> (i,x) for all x
Master SAT problem: these variables + for each recorded 4-set X the exact constraint
"some y outside X dominates X" (aux var z_{X,y} -> arcs y->x for x in X).
Adversary: exact enumeration of all 4-sets containing a base vertex (i,0) or INF (every
Z_m-orbit of 4-sets contains such a set), adds cuts for undominated ones.
Terminal UNSAT => no such tournament (constraints are all valid consequences of S_4).
Terminal model with no undominated 4-set => S_4 tournament found (printed + saved)."""
import sys, json, time, argparse, itertools, hashlib
from pysat.solvers import Solver

ap = argparse.ArgumentParser()
ap.add_argument('--k', type=int, required=True); ap.add_argument('--m', type=int, required=True)
ap.add_argument('--fixed', type=int, default=0); ap.add_argument('--solver', default='cadical195')
ap.add_argument('--maxcuts', type=int, default=300); ap.add_argument('--out', default=None)
ap.add_argument('--symbreak', type=int, default=1)
ap.add_argument('--s', type=int, default=4, help='property S_s')
a = ap.parse_args()
k, m, F = a.k, a.m, a.fixed
assert m % 2 == 1 and F in (0, 1)
N = k * m + F; INF = k * m if F else None
nv = 0
def new():
    global nv; nv += 1; return nv
vin = {(i, d): new() for i in range(k) for d in range(1, (m - 1) // 2 + 1)}
vcr = {(i, j, s): new() for i in range(k) for j in range(i + 1, k) for s in range(m)}
vfx = {i: new() for i in range(k)} if F else {}
nstruct = nv

def lit(u, v):
    """literal true iff u -> v"""
    if u == INF:
        return vfx[v // m]
    if v == INF:
        return -vfx[u // m]
    i, x = divmod(u, m); j, y = divmod(v, m)
    if i == j:
        d = (y - x) % m
        return vin[(i, d)] if d <= (m - 1) // 2 else -vin[(i, m - d)]
    if i < j:
        return vcr[(i, j, (y - x) % m)]
    return -vcr[(j, i, (x - y) % m)]

S = Solver(name=a.solver)
# symmetry breaking (lossless): reversing all of Z_m (x -> -x on every orbit) maps an
# invariant tournament to an invariant one and maps vin[(0,d)] to its negation, so we may
# fix vin[(0,1)] = True.  (Only used if m >= 3.)
if a.symbreak and m >= 3:
    S.add_clause([vin[(0, 1)]])
cuts = set(); ncut = 0
def canon(X):
    """canonical rep of the Z_m-orbit of 4-set X"""
    best = None
    for t in range(m):
        Y = tuple(sorted((v if v == INF else (v // m) * m + ((v % m) + t) % m) for v in X))
        if best is None or Y < best: best = Y
    return best
def add_cut(X):
    global ncut
    zs = []
    for y in range(N):
        if y in X: continue
        ls = [lit(y, x) for x in X]
        z = new(); zs.append(z)
        for l in ls: S.add_clause([-z, l])
    S.add_clause(zs); ncut += 1

base = [i * m for i in range(k)] + ([INF] if F else [])
def adversary(model):
    val = set(l for l in model if l > 0)
    def arc(u, v):
        l = lit(u, v); return (l in val) if l > 0 else (-l not in val)
    In = [0] * N
    for u in range(N):
        for v in range(N):
            if u != v and arc(u, v): In[v] |= 1 << u
    bad = []
    seen = set()
    for b in base:
        others = [v for v in range(N) if v != b]
        def rec(start, mask, chosen):
            if len(chosen) == a.s - 1:
                if not mask:
                    X = canon((b,) + tuple(chosen))
                    if X not in seen:
                        seen.add(X); bad.append(X)
                return len(bad) >= a.maxcuts
            for ii in range(start, len(others)):
                if rec(ii + 1, mask & In[others[ii]], chosen + [others[ii]]): return True
            return False
        if rec(0, In[b], []): return bad, In
    return bad, In

t0 = time.time(); it = 0
tag = f"S{a.s}_k{k}_m{m}_f{F}"
log = open(a.out or f"logs/cegar_{tag}.log", 'w')
def P(*s):
    print(*s); print(*s, file=log); log.flush(); sys.stdout.flush()
P(f"CEGAR S_{a.s} multicirculant k={k} m={m} fixed={F} N={N} structvars={nstruct} solver={a.solver}")
while True:
    it += 1
    if not S.solve():
        P(f"RESULT UNSAT N={N} k={k} m={m} fixed={F} iterations={it} cuts={ncut} time={time.time()-t0:.1f}s")
        break
    model = S.get_model()
    bad, In = adversary(model)
    if not bad:
        P(f"RESULT FOUND N={N} k={k} m={m} fixed={F} iterations={it} time={time.time()-t0:.1f}s")
        outn = [[v for v in range(N) if (In[v] >> u) & 1] for u in range(N)]
        with open(f"certs/found_{tag}.json", 'w') as f:
            json.dump({'N': N, 'out': outn}, f)
        break
    for X in bad:
        if X in cuts: P("ERROR repeated cut", X); sys.exit(3)
        cuts.add(X); add_cut(X)
    if it % 10 == 0 or it < 5:
        P(f"it={it} cuts={ncut} lastbad={len(bad)} t={time.time()-t0:.1f}s")
with open(f"logs/cegar_{tag}.cuts.json", 'w') as f:
    json.dump(sorted(cuts), f)
