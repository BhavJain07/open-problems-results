#!/usr/bin/env python3
"""Independent witness checker (no shared code with gen.py / sa.c).
usage: check_design.py FILE [metric]   FILE: n lines, each with k integers (one run per line).
Checks every column is a permutation of 0..n-1 and prints the minimum pairwise distance."""
import sys
rows = [list(map(int, l.split())) for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
metric = sys.argv[2] if len(sys.argv) > 2 else 'l2'
n, k = len(rows), len(rows[0])
assert all(len(r) == k for r in rows), "ragged"
for c in range(k):
    assert sorted(r[c] for r in rows) == list(range(n)), f"column {c} is not a permutation of 0..{n-1}"
def d(u, v):
    diffs = [abs(x - y) for x, y in zip(u, v)]
    return {'l2': sum(t*t for t in diffs), 'l1': sum(diffs), 'linf': max(diffs)}[metric]
m = min(d(rows[i], rows[j]) for i in range(n) for j in range(i+1, n))
print(f"OK n={n} k={k} metric={metric} min_dist={m}")
