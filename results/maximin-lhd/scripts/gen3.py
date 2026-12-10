#!/usr/bin/env python3
"""Difference (order) encoding for: exists a k=3 LHD on {0..n-1}^3 with min distance >= D ?
Run axis = row index i.  Columns: X(i,a) "row i has coordinate a in column 1", Y(i,b) col 2.
X and Y are permutation matrices.  For every row pair i<j with Delta=j-i:
  La(i,j,t)  is implied true when |a_i-a_j| <= t     (order encoding, La(t) -> La(t+1))
  Lb(i,j,t)  likewise for column 2
  defining clauses:  -X(i,a) v -X(j,a') v La(i,j,|a-a'|)   for 1<=|a-a'|<=tmax
  conflict clauses:  -La(i,j,s) v -Lb(i,j,t)   whenever dist(Delta,s,t) < D, s,t>=1
(only the "implied" direction is needed: any true LHD satisfies the CNF with L set to the true
predicate; conversely in any model, a too-close pair forces both L's true and violates a conflict.)
--sym: z(i,a,b) <-> X(i,a) & Y(i,b), and lex-leader z <=_lex g(z) for all 47 non-identity
elements g of the hyperoctahedral group B3 acting on the cube (sound: lex-min orbit member).
"""
import sys, itertools, argparse

def dist(d, metric):
    if metric == 'l2': return d[0]*d[0]+d[1]*d[1]+d[2]*d[2]
    if metric == 'l1': return abs(d[0])+abs(d[1])+abs(d[2])
    if metric == 'linf': return max(abs(d[0]),abs(d[1]),abs(d[2]))
    raise ValueError(metric)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('n', type=int); ap.add_argument('D', type=int)
    ap.add_argument('--metric', default='l2'); ap.add_argument('--sym', action='store_true')
    ap.add_argument('--views', type=int, default=1)
    ap.add_argument('--nosymlex', action='store_true')
    ap.add_argument('--axperm', action='store_true', help='break axis permutations: h_0<=h_1<=h_2, h_k = L1 distance of the two face points of axis k (other two coords)')
    ap.add_argument('--refl', action='store_true', help='8-fold reflection breaking on rows 0 and n-1')
    ap.add_argument('--cube', default='', help='extra unit literals, comma separated "i:a:b" points to fix')
    ap.add_argument('--facekey', default='', help='"y0,z0": fix row-0 point to (0,y0,z0) and forbid every other face point whose face key is lex-smaller than (y0,z0) (canonical form, see RESULT.md)')
    ap.add_argument('-o', default=None)
    A = ap.parse_args(); n, D, metric = A.n, A.D, A.metric
    R = n - 1
    nv = 0
    def new():
        nonlocal nv; nv += 1; return nv
    X = [[new() for a in range(n)] for i in range(n)]
    Y = [[new() for b in range(n)] for i in range(n)]
    cls = []; add = cls.append
    for M in (X, Y):
        for r in range(n):
            add([M[r][c] for c in range(n)]); add([M[c][r] for c in range(n)])
            for c1 in range(n):
                for c2 in range(c1+1, n):
                    add([-M[r][c1], -M[r][c2]]); add([-M[c1][r], -M[c2][r]])
    nconf = 0
    W = None
    if A.views == 3 or A.axperm:
        W = [[new() for b in range(n)] for a in range(n)]   # W(a,b): some point has cols (a,b)
        M = W
        for r in range(n):
            add([M[r][c] for c in range(n)]); add([M[c][r] for c in range(n)])
            for c1 in range(n):
                for c2 in range(c1+1, n):
                    add([-M[r][c1], -M[r][c2]]); add([-M[c1][r], -M[c2][r]])
    T = lambda M: [[M[c][r] for c in range(n)] for r in range(n)]
    views = [(X, Y)] if A.views == 1 else [(X, Y), (T(X), W), (T(Y), T(W))]
    for (MU, MV) in views:
      for i in range(n):
          for j in range(i+1, n):
              dl = j - i
              if dist((dl,1,1), metric) >= D: continue
              tmax = max(s for s in range(1, n) if dist((dl,s,1), metric) < D)
              La = [None] + [new() for t in range(tmax)]
              Lb = [None] + [new() for t in range(tmax)]
              for L, M in ((La, MU), (Lb, MV)):
                  for t in range(1, tmax): add([-L[t], L[t+1]])
                  for a in range(n):
                      for a2 in range(n):
                          d = abs(a - a2)
                          if 1 <= d <= tmax: add([-M[i][a], -M[j][a2], L[d]])
              for s in range(1, tmax+1):
                  ts = [t for t in range(1, tmax+1) if dist((dl,s,t), metric) < D]
                  if ts: add([-La[s], -Lb[max(ts)]]); nconf += 1
    nsym = 0
    if A.sym or A.cube or W is not None:
        Z = {}
        for i in range(n):
            for a in range(n):
                for b in range(n):
                    v = new(); Z[(i,a,b)] = v
                    add([-v, X[i][a]]); add([-v, Y[i][b]]); add([v, -X[i][a], -Y[i][b]])
                    if W is not None: add([-v, W[a][b]])
    if W is not None:
        for a in range(n):
            for b in range(n): add([-W[a][b]] + [Z[(i,a,b)] for i in range(n)])
    if A.sym and not A.nosymlex:
        pts = sorted(Z)
        for perm in itertools.permutations(range(3)):
            for refl in itertools.product((0,1), repeat=3):
                if perm == (0,1,2) and refl == (0,0,0): continue
                def g(p):
                    q = [p[perm[k]] for k in range(3)]
                    return tuple(R-q[k] if refl[k] else q[k] for k in range(3))
                e_prev = None
                for p in pts:
                    x = Z[p]; y = Z[g(p)]
                    if x == y: continue
                    pre = [] if e_prev is None else [-e_prev]
                    add(pre + [-x, y]); nsym += 1
                    e = new(); add(pre + [x, -y, e]); nsym += 1
                    e_prev = e
    if A.cube:
        for tok in A.cube.split(','):
            s = tok.strip()
            if not s: continue
            neg = s.startswith('-'); s = s.lstrip('-')
            i,a,b = map(int, s.split(':')); add([-Z[(i,a,b)] if neg else Z[(i,a,b)]])
    if A.refl:
        # a_0 < a_R ; b_0 < b_R ; a_0 + a_R <= R.   Sound: reflect col1 / col2 to get the first two;
        # if a_0+a_R > R apply central inversion (all 3 reflections), which keeps the first two
        # conditions and maps a_0+a_R to 2R-(a_0+a_R) < R.
        for M in (X, Y):
            for u in range(n):
                for v in range(n):
                    if u >= v: add([-M[0][u], -M[R][v]])
        for u in range(n):
            for v in range(n):
                if u + v > R: add([-X[0][u], -X[R][v]])
    if A.axperm:
        # h_k (reflection invariant, permuted by axis permutations) for each axis k.
        # Sound with --refl: first permute axes to sort h, then apply reflections (which fix h).
        def facepair(M1, M2):
            # M1[c][x]: face point at coord c has other-coord1 x ; M2 likewise other-coord2
            Hs = []
            Es = []
            for M in (M1, M2):
                E = [None] + [new() for d in range(R)]   # E[d] : |x_0 - x_R| = d  (d>=1)
                for u in range(n):
                    for v in range(n):
                        if u != v: add([-M[0][u], -M[R][v], E[abs(u-v)]])
                for d1 in range(1, R+1):
                    for d2 in range(d1+1, R+1): add([-E[d1], -E[d2]])
                Es.append(E)
            H = [None] + [new() for v in range(2*R)]      # H[v]: h >= v, v=1..2R
            for v in range(1, 2*R): add([-H[v+1], H[v]])
            for d1 in range(1, R+1):
                for d2 in range(1, R+1):
                    add([-Es[0][d1], -Es[1][d2], H[d1+d2]])
                    if d1+d2+1 <= 2*R: add([-Es[0][d1], -Es[1][d2], -H[d1+d2+1]])
            return H
        H0 = facepair(X, Y)
        H1 = facepair(T(X), W)
        H2 = facepair(T(Y), T(W))
        for v in range(1, 2*R+1):
            add([-H0[v], H1[v]]); add([-H1[v], H2[v]])
    if A.facekey:
        y0, z0 = map(int, A.facekey.split(','))
        fold = lambda c: min(c, R - c)
        key = lambda u, v: tuple(sorted((fold(u), fold(v))))
        k0 = (y0, z0)
        assert y0 <= z0 <= R // 2
        add([X[0][y0]]); add([Y[0][z0]])
        for x in range(1, n):
            for y in range(n):
                for z in range(n):
                    bad = (x == R and key(y, z) < k0) or (y in (0, R) and key(x, z) < k0) or (z in (0, R) and key(x, y) < k0)
                    if bad: add([-X[x][y], -Y[x][z]])
    out = open(A.o, 'w') if A.o else sys.stdout
    out.write(f"c maximin LHD (diff-encoding) k=3 n={n} D={D} metric={metric} sym={A.sym} cube={A.cube}\n")
    out.write(f"p cnf {nv} {len(cls)}\n")
    out.write(''.join(' '.join(map(str, c)) + ' 0\n' for c in cls))
    sys.stderr.write(f"n={n} D={D} {metric}: vars={nv} clauses={len(cls)} conflicts={nconf} sym={nsym}\n")
main()
