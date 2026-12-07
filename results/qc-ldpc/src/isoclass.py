#!/usr/bin/env python3
"""Count isomorphism classes of 3 x L exponent matrices mod p (equivalence:
row/column permutations, adding constants to rows/columns, multiplying by
units).  Reads 'row1:'/'row2:' blocks (row0 = 0) from g3 PRINTALL output."""
import sys, itertools, math
p = int(sys.argv[1]); sols = []; cur = {}
for line in open(sys.argv[2]):
    if line.startswith('row1:'): cur['x'] = list(map(int, line.split()[1:]))
    if line.startswith('row2:'):
        cur['y'] = list(map(int, line.split()[1:])); sols.append((cur['x'], cur['y'])); cur = {}
units = [u for u in range(1, p) if math.gcd(u, p) == 1]
def canon(x, y):
    L = len(x); best = None
    cols = [(0, x[j], y[j]) for j in range(L)]
    for perm in itertools.permutations(range(3)):
        c2 = [tuple(c[perm[r]] - c[perm[0]] for r in range(3)) for c in cols]
        for ref in range(L):
            c3 = [((a[1] - c2[ref][1]) % p, (a[2] - c2[ref][2]) % p) for a in c2]
            for u in units:
                t = tuple(sorted(((u * a) % p, (u * b) % p) for a, b in c3))
                if best is None or t < best: best = t
    return best
classes = {canon(x, y) for x, y in sols}
print(f"p={p} solutions_read={len(sols)} isomorphism_classes={len(classes)}")
for c in sorted(classes): print("  ", c)
