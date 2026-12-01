#!/usr/bin/env python3
"""Second-level split of a cube (n=k^2 rigid instance): enumerate the internal matching of
A_2 and the A_2-A_3 diagonal bits (S5 puts all A_2-A_3 edges on the diagonal).
Complete: internal edges of a block form a matching; a vertex of A_2 with no in-block
neighbour has its own slot empty, hence (<=1 empty slot) all cross slots filled, in particular
its A_3 diagonal bit is 1; mated vertices are unrestricted here.
usage: subcubes.py k cubes.txt idx > sub.txt"""
import sys, itertools
k = int(sys.argv[1]); n = k * k; D = k + 1; bs = k - 2
def var(i, j):
    if i > j: i, j = j, i
    return i * n - i * (i + 1) // 2 + (j - i - 1) + 1
B = [list(range(D + 1 + b * bs, D + 1 + (b + 1) * bs)) for b in range(D)]
base = [l for l in open(sys.argv[2]) if not l.startswith('c')][int(sys.argv[3])].split()[:-1]
A2, A3 = B[1], B[2]
pairs = list(itertools.combinations(range(bs), 2))
def matchings():
    res = [[]]
    for r in range(1, bs // 2 + 1):
        for M in itertools.combinations(pairs, r):
            used = [v for e in M for v in e]
            if len(set(used)) == len(used): res.append(list(M))
    return res
cnt = 0
for M in matchings():
    mated = {v for e in M for v in e}
    free = [s for s in range(bs) if s in mated]
    for bits in itertools.product([0, 1], repeat=len(free)):
        db = {s: 1 for s in range(bs)}
        for s, b in zip(free, bits): db[s] = b
        lits = list(base)
        for p, q in pairs:
            lits.append(str(var(A2[p], A2[q]) if (p, q) in M else -var(A2[p], A2[q])))
        for s in range(bs):
            lits.append(str(var(A2[s], A3[s]) if db[s] else -var(A2[s], A3[s])))
        print(' '.join(lits) + ' 0'); cnt += 1
print('c %d subcubes' % cnt, file=sys.stderr)
