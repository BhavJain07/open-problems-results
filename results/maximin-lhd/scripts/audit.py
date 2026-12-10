#!/usr/bin/env python3
"""Semantic audit of the base CNF used in an UNSAT certificate.
usage: audit.py BASE.cnf n D DESIGN [metric]
For each of the 48 cube-symmetry images of DESIGN, fix its X/Y variables by unit clauses
(X(i,a)=1+i*n+a, Y(i,b)=1+n*n+i*n+b) and solve.  Expectation:
  min dist >= D  ->  at least one image SAT (encoding does not exclude feasible designs,
                     symmetry breaking keeps >=1 orbit member)
  min dist <  D  ->  all images UNSAT (encoding excludes infeasible designs)."""
import sys, itertools, subprocess, os, tempfile
base, n, D, des = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
metric = sys.argv[5] if len(sys.argv) > 5 else 'l2'
CAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../five-sages/tools/cadical')
pts = [tuple(map(int, l.split())) for l in open(des) if l.strip() and not l.startswith('#')]
R = n - 1
def dist(p, q):
    d = [abs(x - y) for x, y in zip(p, q)]
    return {'l2': sum(t*t for t in d), 'l1': sum(d), 'linf': max(d)}[metric]
md = min(dist(p, q) for p, q in itertools.combinations(pts, 2))
lines = open(base).read().split('\n')
hdr = [l for l in lines if l.startswith('p cnf')][0].split()
nv, nc = int(hdr[2]), int(hdr[3])
body = '\n'.join(l for l in lines if l and l[0] not in 'pc')
nsat = 0
for perm in itertools.permutations(range(3)):
    for refl in itertools.product((0, 1), repeat=3):
        img = []
        for p in pts:
            q = [p[perm[k]] for k in range(3)]
            img.append(tuple(R - q[k] if refl[k] else q[k] for k in range(3)))
        units = []
        for (i, a, b) in img:
            units += [f"{1 + i*n + a} 0", f"{1 + n*n + i*n + b} 0"]
        with tempfile.NamedTemporaryFile('w', suffix='.cnf', dir=os.path.dirname(os.path.abspath(base)), delete=False) as f:
            f.write(f"p cnf {nv} {nc + len(units)}\n{body}\n" + '\n'.join(units) + '\n'); fn = f.name
        r = subprocess.run([CAD, '-q', fn], capture_output=True, text=True).stdout
        os.unlink(fn)
        nsat += ('s SATISFIABLE' in r)
ok = (nsat >= 1) if md >= D else (nsat == 0)
print(f"{'PASS' if ok else 'FAIL'} design min_dist={md} D={D}: {nsat}/48 images SAT")
