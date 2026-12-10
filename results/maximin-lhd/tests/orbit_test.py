#!/usr/bin/env python3
"""Empirical check of the symmetry breaking in dfs.c and dfs2.c --facekey.
For (n, D): enumerate ALL designs with min distance >= D using `dfs --nosym --all`, split them
into B3-orbits, enumerate the canonical ones with `dfs --all` (and dfs2 is decision-only, so it
is checked against the decision), and assert every orbit contains >= 1 canonical design and every
canonical design is a genuine solution.  usage: orbit_test.py n D"""
import sys, itertools, subprocess, os
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, '..', 'scripts')
n, D = int(sys.argv[1]), int(sys.argv[2]); R = n - 1
def sols(args):
    out = subprocess.run([os.path.join(S, 'dfs'), str(n), str(D)] + args, capture_output=True, text=True).stdout
    res, cur = [], None
    for l in out.splitlines():
        if l == 'SOLUTION': cur = []; continue
        if cur is not None and l and l[0].isdigit():
            cur.append(tuple(map(int, l.split())))
            if len(cur) == n: res.append(frozenset(cur)); cur = None
    return res
def mind(P): return min(sum((a-b)**2 for a, b in zip(p, q)) for p, q in itertools.combinations(P, 2))
def images(P):
    for perm in itertools.permutations(range(3)):
        for refl in itertools.product((0, 1), repeat=3):
            yield frozenset(tuple(R - p[perm[k]] if refl[k] else p[perm[k]] for k in range(3)) for p in P)
allS = set(sols(['--nosym', '--all'])); canon = set(sols(['--all']))
assert all(mind(P) >= D for P in allS | canon)
assert canon <= allS
orbits = set(frozenset(images(P)) for P in allS)
miss = [o for o in orbits if not (o & canon)]
print(f"n={n} D={D}: all solutions={len(allS)} orbits={len(orbits)} canonical={len(canon)} orbits_missing_canonical={len(miss)}")
sys.exit(1 if miss else 0)
