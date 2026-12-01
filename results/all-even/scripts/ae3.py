"""SAT search (CryptoMiniSat, native XOR) for all-even / line-all-even sets in a
finite universe U of integer points in Z^3, optionally invariant under a finite
group G of integer matrices (acting linearly about the origin).

Facts used (see WRITEUP.md):
  * all-even in R^3  <=>  |S| even, and for every secant direction d the number of
    lines || d is even (line condition L_d), and for every u = d1 x d2 (two
    non-parallel secant directions) the number of planes _|_ u is even (P_u).
    (For u orthogonal to only one secant class d, m_S(u) = n_S(d); for u orthogonal
    to no secant, m_S(u) = |S|.)
  * line-all-even: |S| even and L_d for all d.
Since S is a subset of U, it suffices to impose L_d / P_u for directions d / normals u
determined by U (the conditions for other directions are vacuous for S).

Usage: python ae3.py --box a b c [--mode ae|lae] [--group NAME] [--extra ...]
"""
import argparse, sys, time, itertools
from math import gcd

def prim(v):
    g = 0
    for c in v: g = gcd(g, abs(c))
    v = tuple(c // g for c in v)
    for c in v:
        if c != 0:
            return v if c > 0 else tuple(-x for x in v)
    raise ValueError("zero vector")

def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

def matvec(M, v):
    return tuple(sum(M[i][j]*v[j] for j in range(3)) for i in range(3))

def transpose(M):
    return tuple(tuple(M[j][i] for j in range(3)) for i in range(3))

def matmul(A, B):
    return tuple(tuple(sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)) for i in range(3))

I3 = ((1,0,0),(0,1,0),(0,0,1))

def gen_group(gens):
    G = {I3}
    frontier = [I3]
    while frontier:
        nf = []
        for g in frontier:
            for h in gens:
                k = matmul(g, h)
                if k not in G:
                    G.add(k); nf.append(k)
        frontier = nf
        if len(G) > 1000: raise ValueError("group too big")
    return sorted(G)

GROUPS = {
    'none': [],
    # cyclic permutation of coordinates (C3 about (1,1,1))
    'C3': [((0,0,1),(1,0,0),(0,1,0))],
    # all coordinate permutations (C3v)
    'C3v': [((0,0,1),(1,0,0),(0,1,0)), ((0,1,0),(1,0,0),(0,0,1))],
    # C3 on hexagonal lattice in (x,y), plus z->-z  (C3h): rotation (x,y)->(-y,x-y)
    'C3h': [((0,-1,0),(1,-1,0),(0,0,1)), ((1,0,0),(0,1,0),(0,0,-1))],
    'C3hex': [((0,-1,0),(1,-1,0),(0,0,1))],
    # C3 hex + mirror (x,y)->(y,x) : C3v on hex lattice
    'C3vhex': [((0,-1,0),(1,-1,0),(0,0,1)), ((0,1,0),(1,0,0),(0,0,1))],
    # D3h on hex lattice
    'C3vhex_h': [((0,-1,0),(1,-1,0),(0,0,1)), ((0,1,0),(1,0,0),(0,0,1)), ((1,0,0),(0,1,0),(0,0,-1))],
    # single mirror z -> -z
    'Cs': [((1,0,0),(0,1,0),(0,0,-1))],
    # single mirror x<->y
    'Csd': [((0,1,0),(1,0,0),(0,0,1))],
    # T_d (for reproducing the line-all-even example; contains half-turns)
    'T': [((0,0,1),(1,0,0),(0,1,0)), ((-1,0,0),(0,-1,0),(0,0,1))],
    'O': [((0,0,1),(1,0,0),(0,1,0)), ((0,-1,0),(1,0,0),(0,0,1))],
    'D3': [((0,0,1),(1,0,0),(0,1,0)), ((0,-1,0),(-1,0,0),(0,0,-1))],
    'Td': [((0,0,1),(1,0,0),(0,1,0)), ((0,1,0),(1,0,0),(0,0,1)), ((-1,0,0),(0,-1,0),(0,0,1))],
}

def build(U, G, mode, verbose=True, forbid=(), require=()):
    import pycryptosat
    U = sorted(set(U))
    Uset = set(U)
    for g in G:
        for p in U:
            assert matvec(g, p) in Uset, ("universe not G-invariant", g, p)
    # point orbits
    orb = {}
    norb = 0
    for p in U:
        if p in orb: continue
        norb += 1
        for g in G:
            orb[matvec(g, p)] = norb
    nvar = [norb]
    def newvar():
        nvar[0] += 1
        return nvar[0]
    clauses = []
    xors = []
    orcache = {}
    def OR(vs):
        vs = tuple(sorted(set(vs)))
        if len(vs) == 1: return vs[0]
        if vs in orcache: return orcache[vs]
        y = newvar()
        for v in vs: clauses.append([-v, y])
        clauses.append([-y] + list(vs))
        orcache[vs] = y
        return y
    def add_xor(vs, rhs):
        # XOR of variables (with multiplicity cancellation) == rhs
        cnt = {}
        for v in vs: cnt[v] = cnt.get(v, 0) ^ 1
        vs = [v for v, c in cnt.items() if c]
        if not vs:
            if rhs: raise ValueError("trivially UNSAT xor")
            return
        xors.append((vs, rhs))
    # |S| even: sum over points of x = 0 mod 2  (orbit var counted |orbit| times)
    add_xor([orb[p] for p in U], False)
    # nonempty
    clauses.append(list(range(1, norb+1)))
    t0 = time.time()
    D = sorted({prim(tuple(q[i]-p[i] for i in range(3))) for p, q in itertools.combinations(U, 2)})
    def orbit_rep_dirs(dirs, act):
        reps = []
        seen = set()
        for d in dirs:
            if d in seen: continue
            reps.append(d)
            for g in G:
                seen.add(prim(act(g, d)))
        return reps
    Drep = orbit_rep_dirs(D, lambda g, d: matvec(g, d))
    nline = 0
    for d in Drep:
        lines = {}
        for p in U:
            lines.setdefault(cross(d, p), []).append(orb[p])
        add_xor([OR(vs) for vs in lines.values()], False)
        nline += 1
    if verbose: print(f"|U|={len(U)} orbits={norb} |G|={len(G)} dirs={len(D)} reps={len(Drep)}  t={time.time()-t0:.1f}s", flush=True)
    nplane = 0
    if mode == 'ae':
        N = set()
        for i in range(len(D)):
            di = D[i]
            for j in range(i+1, len(D)):
                N.add(prim(cross(di, D[j])))
        N = sorted(N)
        GT = [transpose(g) for g in G]
        # functional u transforms as u -> g^{-T} u; orbit of u under {g^T} is the same set
        Nrep = []
        seen = set()
        for u in N:
            if u in seen: continue
            Nrep.append(u)
            for g in GT: seen.add(prim(matvec(g, u)))
        if verbose: print(f"normals={len(N)} reps={len(Nrep)} t={time.time()-t0:.1f}s", flush=True)
        for u in Nrep:
            planes = {}
            for p in U:
                planes.setdefault(u[0]*p[0]+u[1]*p[1]+u[2]*p[2], []).append(orb[p])
            add_xor([OR(vs) for vs in planes.values()], False)
            nplane += 1
    for p in forbid:
        clauses.append([-orb[p]])
    for p in require:
        clauses.append([orb[p]])
    if verbose: print(f"vars={nvar[0]} clauses={len(clauses)} xors={len(xors)} t={time.time()-t0:.1f}s", flush=True)
    return U, orb, norb, clauses, xors, nvar[0]

def coplanar_plane(S):
    """Return (u, c) with u.p == c for all p in S if S coplanar, else None."""
    p0 = S[0]
    V = [tuple(p[i]-p0[i] for i in range(3)) for p in S[1:]]
    for a, b in itertools.combinations(V, 2):
        c = cross(a, b)
        if c != (0, 0, 0):
            if all(sum(c[i]*w[i] for i in range(3)) == 0 for w in V):
                return c, sum(c[i]*p0[i] for i in range(3))
            return None
    return 'collinear'

def card_le(lits, K, newvar):
    """Sequential counter: sum(lits) <= K. Returns clauses."""
    n = len(lits)
    cl = []
    s = [[newvar() for _ in range(K)] for _ in range(n)]
    for i in range(n):
        x = lits[i]
        cl.append([-x, s[i][0]])
        if i > 0:
            for j in range(K):
                cl.append([-s[i-1][j], s[i][j]])
            for j in range(1, K):
                cl.append([-x, -s[i-1][j-1], s[i][j]])
            cl.append([-x, -s[i-1][K-1]])
    return cl

def solve(U, orb, norb, clauses, xors, threads=1, extra_clauses=(), maxsols=1, verbose=True,
          spanning=False, maxcard=0, nvar0=None, outfile=None):
    import pycryptosat
    s = pycryptosat.Solver(threads=threads)
    for c in clauses: s.add_clause(c)
    for c in extra_clauses: s.add_clause(list(c))
    for vs, rhs in xors: s.add_xor_clause(vs, rhs)
    if maxcard:
        top = [nvar0]
        def nv():
            top[0] += 1
            return top[0]
        for c in card_le([orb[p] for p in U], maxcard, nv):
            s.add_clause(c)
    sols = []
    ncut = 0
    while len(sols) < maxsols:
        t0 = time.time()
        sat, model = s.solve()
        if verbose and (not spanning or not sat or ncut % 50 == 0):
            print(f"solve: {sat} in {time.time()-t0:.1f}s (cuts so far {ncut})", flush=True)
        if not sat: break
        S = [p for p in U if model[orb[p]]]
        if spanning:
            cp = coplanar_plane(S)
            if cp is not None:
                if cp == 'collinear':
                    raise RuntimeError("collinear solution?")
                u, c = cp
                off = sorted({orb[p] for p in U if sum(u[i]*p[i] for i in range(3)) != c})
                s.add_clause(off)
                ncut += 1
                continue
        on = [v for v in range(1, norb+1) if model[v]]
        sols.append(S)
        print(len(S), S, flush=True)
        if outfile:
            with open(outfile, 'a') as f:
                f.write(' '.join(f"{p[0]},{p[1]},{p[2]}" for p in S) + '\n')
        s.add_clause([-v for v in on] + [v for v in range(1, norb+1) if not model[v]])
    return sols

def box(a, b, c, center=False):
    if center:
        return [(x, y, z) for x in range(-a, a+1) for y in range(-b, b+1) for z in range(-c, c+1)]
    return [(x, y, z) for x in range(a) for y in range(b) for z in range(c)]

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--box', nargs=3, type=int)
    ap.add_argument('--center', action='store_true')
    ap.add_argument('--hexball', nargs=2, type=int, help='hex lattice: R Z  (points with hex-norm<=R, |z|<=Z)')
    ap.add_argument('--mode', default='ae')
    ap.add_argument('--group', default='none')
    ap.add_argument('--threads', type=int, default=1)
    ap.add_argument('--maxsols', type=int, default=1)
    ap.add_argument('--out', default=None)
    ap.add_argument('--maxsize', type=int, default=0)
    ap.add_argument('--spanning', action='store_true')
    ap.add_argument('--faces', action='store_true', help='require S to meet all 6 faces of the box (valid when smaller boxes are UNSAT)')
    ap.add_argument('--base', default=None, help='file of 2D base points; U = base x [0,height)')
    ap.add_argument('--height', type=int, default=3)
    a = ap.parse_args()
    G = gen_group(GROUPS[a.group])
    if a.box:
        U = box(*a.box, center=a.center)
    elif a.hexball:
        R, Z = a.hexball
        # hex norm in basis (1,0),(0,1) with rotation (x,y)->(-y,x-y): x^2 - xy + y^2
        U = [(x, y, z) for x in range(-R, R+1) for y in range(-R, R+1) for z in range(-Z, Z+1)
             if x*x - x*y + y*y <= R*R]
    forbid, require = (), ()
    if a.base:
        B = [tuple(map(int, l.split())) for l in open(a.base) if l.strip()]
        U = [(x, y, z) for (x, y) in B for z in range(a.height)]
    data = build(U, G, a.mode)
    U, orb, norb, clauses, xors, nv = data
    extra = []
    if a.faces and a.box:
        for ax in range(3):
            vals = sorted({p[ax] for p in U})
            for v in (vals[0], vals[-1]):
                extra.append(sorted({orb[p] for p in U if p[ax] == v}))
    if a.base:
        for (x, y) in B:
            extra.append(sorted({orb[(x, y, z)] for z in range(a.height)}))
    sols = solve(U, orb, norb, clauses, xors, threads=a.threads, maxsols=a.maxsols,
                 spanning=a.spanning, maxcard=a.maxsize, nvar0=nv, extra_clauses=extra,
                 outfile=(a.out + '.stream') if a.out else None)
    if a.out and sols:
        with open(a.out, 'w') as f:
            for S in sols:
                f.write(' '.join(f"{p[0]},{p[1]},{p[2]}" for p in S) + '\n')
