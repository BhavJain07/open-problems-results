#!/usr/bin/env python3
"""CNF for: does a k=3 Latin hypercube design on {0..n-1}^3 with n points exist
whose minimum pairwise distance is >= D?  (metric: l2 = squared Euclidean, l1, linf)

Variables
  z(p)      point p=(i,a,b) is in the design             (n^3)
  P0(a,b)   some point has coords 1,2 = (a,b)            (projection dropping axis 0)
  P1(i,b)   some point has coords 0,2 = (i,b)
  P2(i,a)   some point has coords 0,1 = (i,a)
Each projection is a permutation matrix (exactly one per row/col); z(p) implies its three
projections, and P2(i,a) -> OR_b z(i,a,b) (similarly the others).  Hence the z-set is exactly an
LHD: n points, all coordinates distinct along every axis.
Conflicts: binary clause -z(p) v -z(q) whenever p,q differ in all coords and dist(p,q) < D.
Symmetry breaking (optional, --sym): lex-leader  z <=_lex g(z)  for each of the 47 non-identity
elements of the hyperoctahedral group B3 (axis permutations x reflections), variable order = index
order of z.  Sound: every orbit of solutions contains its lex-minimal member.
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
    ap.add_argument('-o', default=None)
    A = ap.parse_args(); n, D, metric = A.n, A.D, A.metric
    N3 = n**3
    z = lambda i,a,b: 1 + (i*n + a)*n + b
    base = N3
    P = [lambda a,b,o=base: o + 1 + a*n + b,
         lambda a,b,o=base+n*n: o + 1 + a*n + b,
         lambda a,b,o=base+2*n*n: o + 1 + a*n + b]
    nv = base + 3*n*n
    cls = []
    add = cls.append
    # projections are permutation matrices
    for k in range(3):
        for r in range(n):
            add([P[k](r,c) for c in range(n)])
            add([P[k](c,r) for c in range(n)])
            for c1 in range(n):
                for c2 in range(c1+1, n):
                    add([-P[k](r,c1), -P[k](r,c2)])
                    add([-P[k](c1,r), -P[k](c2,r)])
    # channeling
    for i in range(n):
        for a in range(n):
            for b in range(n):
                v = z(i,a,b)
                add([-v, P[0](a,b)]); add([-v, P[1](i,b)]); add([-v, P[2](i,a)])
    for r in range(n):
        for c in range(n):
            add([-P[0](r,c)] + [z(t,r,c) for t in range(n)])
            add([-P[1](r,c)] + [z(r,t,c) for t in range(n)])
            add([-P[2](r,c)] + [z(r,c,t) for t in range(n)])
    # conflicts
    offs = []
    R = n-1
    for d0 in range(1, R+1):
        for d1 in range(-R, R+1):
            for d2 in range(-R, R+1):
                if d1 == 0 or d2 == 0: continue
                if dist((d0,d1,d2), metric) < D: offs.append((d0,d1,d2))
    nconf = 0
    for (d0,d1,d2) in offs:
        for i in range(n-d0):
            for a in range(max(0,-d1), min(n, n-d1)):
                for b in range(max(0,-d2), min(n, n-d2)):
                    add([-z(i,a,b), -z(i+d0,a+d1,b+d2)]); nconf += 1
    nsym = 0
    if A.sym:
        pts = [(i,a,b) for i in range(n) for a in range(n) for b in range(n)]
        for perm in itertools.permutations(range(3)):
            for refl in itertools.product((0,1), repeat=3):
                if perm == (0,1,2) and refl == (0,0,0): continue
                def g(p):
                    q = [p[perm[k]] for k in range(3)]
                    return tuple(R-q[k] if refl[k] else q[k] for k in range(3))
                # lex chain z <= g(z)
                e_prev = None   # None = true
                for p in pts:
                    x = z(*p); y = z(*g(p))
                    if x == y: continue
                    pre = [] if e_prev is None else [-e_prev]
                    add(pre + [-x, y]); nsym += 1
                    nv += 1; e = nv
                    add(pre + [x, -y, e]); nsym += 1
                    e_prev = e
    out = open(A.o, 'w') if A.o else sys.stdout
    w = out.write
    w(f"c maximin LHD k=3 n={n} D={D} metric={metric} sym={A.sym} conflicts={nconf}\n")
    w(f"p cnf {nv} {len(cls)}\n")
    w(''.join(' '.join(map(str, c)) + ' 0\n' for c in cls))
    sys.stderr.write(f"n={n} D={D} {metric}: vars={nv} clauses={len(cls)} conflicts={nconf} sym={nsym}\n")

main()
