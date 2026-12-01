"""Emit all graphs on n<=6 vertices up to isomorphism (brute force) in target12 input format."""
import itertools, sys
n = int(sys.argv[1]); pairs = [(i, j) for i in range(n) for j in range(i+1, n)]
perms = list(itertools.permutations(range(n))); seen = set(); k = 0
for bits in range(1 << len(pairs)):
    E = [pairs[t] for t in range(len(pairs)) if bits >> t & 1]
    c = min(tuple(sorted(tuple(sorted((p[a], p[b]))) for a, b in E)) for p in perms)
    if c in seen: continue
    seen.add(c); adj = [0]*n
    for a, b in E: adj[a] |= 1 << b; adj[b] |= 1 << a
    print(n, f"g{n}_{k}", *adj); k += 1
