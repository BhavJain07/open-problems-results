#!/usr/bin/env python3
"""Independent brute-force checker: is the given digraph a tournament with property S_k?
Input JSON {"N": n, "out": [[out-neighbours of v] for v]}.  Checks every k-subset
(itertools.combinations, no symmetry assumptions) for a dominator outside it."""
import json, sys, itertools
d = json.load(open(sys.argv[1])); k = int(sys.argv[2]) if len(sys.argv) > 2 else 4
N = d['N']; out = [set(o) for o in d['out']]
for u in range(N):
    assert u not in out[u]
    for v in range(u + 1, N):
        assert (v in out[u]) != (u in out[v]), (u, v)
dominators_of = lambda X: [y for y in range(N) if y not in X and all(x in out[y] for x in X)]
bad = 0
for X in itertools.combinations(range(N), k):
    if not dominators_of(X):
        bad += 1
        if bad <= 5: print("undominated", X)
print(f"N={N} tournament=OK S_{k}={'YES' if bad == 0 else 'NO'} undominated={bad}")
