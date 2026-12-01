#!/usr/bin/env python3
"""Enumerate 'missing-slot matrices' mu for the core case (s=1, every block has 2 internal edges).
mu[i][j] (i,j non-partner blocks) = number of vertices of A_i with no neighbour in A_j
= 5 - e(A_i,A_j) (symmetric). Each block has exactly 4 mated vertices, each missing exactly one
cross slot, and the unmated vertex misses none, so every row sums to 4.
Output: one representative per orbit under the block-pair group (S2 wr S4, order 384)."""
import itertools, sys
NB = 8
pairs = [(i, j) for i in range(NB) for j in range(i + 1, NB) if j != (i ^ 1)]
def group():
    G = []
    for pp in itertools.permutations(range(4)):
        for fl in itertools.product([0, 1], repeat=4):
            g = [0] * NB
            for p in range(4):
                for s in range(2):
                    g[2 * p + s] = 2 * pp[p] + (s ^ fl[p])
            G.append(g)
    return G
G = group()
sols = []
def rec(idx, mu, rows):
    if idx == len(pairs):
        if all(r == 4 for r in rows): sols.append(dict(mu))
        return
    i, j = pairs[idx]
    # remaining capacity check
    for val in range(0, 5):
        if rows[i] + val > 4 or rows[j] + val > 4: break
        # last pair for row i? ensure feasibility: i's remaining pairs
        mu[(i, j)] = val; rows[i] += val; rows[j] += val
        ok = True
        for r in (i, j):
            rem = [p for p in pairs[idx + 1:] if r in p]
            if not rem and rows[r] != 4: ok = False
        if ok: rec(idx + 1, mu, rows)
        rows[i] -= val; rows[j] -= val; del mu[(i, j)]
rec(0, {}, [0] * NB)
def key(mu, g):
    return tuple(mu[tuple(sorted((g[i], g[j])))] if False else 0 for i, j in pairs)
def canon(mu):
    best = None
    for g in G:
        inv = [0] * NB
        for a, b in enumerate(g): inv[b] = a
        t = tuple(mu[tuple(sorted((inv[i], inv[j])))] for i, j in pairs)
        if best is None or t > best: best = t
    return best
reps = sorted({canon(m) for m in sols}, reverse=True)
print('c total %d matrices, %d orbits' % (len(sols), len(reps)), file=sys.stderr)
for t in reps:
    print(' '.join(map(str, t)))
