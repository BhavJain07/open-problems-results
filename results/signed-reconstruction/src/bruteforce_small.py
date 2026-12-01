"""First-principles brute force (no reduction, no group theory) for n = 4, 5.

Enumerates ALL labelled signed graphs on n vertices (3^(n choose 2) of them),
computes canonical forms by minimising over all n! relabellings, computes the
switching deck straight from the definition, and counts isomorphism classes
that share their deck with a non-isomorphic class.
Expected (paper, Example 2.2 + Prop. 2.3): n=4 -> 61 of 66 non-reconstructible; n=5 -> 0 of 792.
"""
import itertools, sys
from collections import defaultdict

n = int(sys.argv[1])
pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
pidx = {p: k for k, p in enumerate(pairs)}
perms = list(itertools.permutations(range(n)))
# position map: for perm p, new tuple position k gets old pair index
pmaps = []
for p in perms:
    inv = [0] * n
    for i, pi in enumerate(p):
        inv[pi] = i
    # relabel vertex i -> p[i]; new value at pair (a,b) = old value at (inv a, inv b)
    pmaps.append([pidx[tuple(sorted((inv[a], inv[b])))] for (a, b) in pairs])


def canon(t):
    return min(tuple(t[m[k]] for k in range(len(pairs))) for m in pmaps)


def switch(t, v):
    return tuple(-t[k] if (v in pairs[k]) else t[k] for k in range(len(pairs)))


classes = {}
for t in itertools.product((-1, 0, 1), repeat=len(pairs)):
    c = canon(t)
    if c not in classes:
        classes[c] = None
for c in classes:
    classes[c] = tuple(sorted(canon(switch(c, v)) for v in range(n)))
bydeck = defaultdict(list)
for c, d in classes.items():
    bydeck[d].append(c)
nonrec = sum(len(L) for L in bydeck.values() if len(L) > 1)
print(f"n={n} iso_classes={len(classes)} nonreconstructible={nonrec} reconstructible={len(classes)-nonrec}")
