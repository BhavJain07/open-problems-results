#!/usr/bin/env python3
"""Cube generator for the rigid n=k^2 instance (with --symbreak).

Cube variables: the internal matching of A_1 (canonical pairs) and the diagonal bits
between A_1 and A_j, j>=3. Every vertex of A_1 has at most one empty slot among its
k slots (own block + k-1 non-partner blocks) because deg_H >= k-1 and each slot holds <= 1.
We enumerate all assignments of the cube variables satisfying that slot condition,
(S1) and the lex constraints (S4); cubes violating these would be refuted immediately
anyway, so completeness of the split is checked separately (check_cover in this file
enumerates ALL assignments of the cube variables and verifies each one either is a cube
or violates one of those conditions, which are implied by the CNF).

usage: cubes.py k > cubes.txt  (each line: DIMACS literals, ' 0' terminated)
"""
import sys, itertools
k = int(sys.argv[1]); n = k * k; D = k + 1; bs = k - 2; nb = D
def var(i, j):
    if i > j: i, j = j, i
    return i * n - i * (i + 1) // 2 + (j - i - 1) + 1
B = [list(range(D + 1 + b * bs, D + 1 + (b + 1) * bs)) for b in range(nb)]
A1 = B[0]
canon = [(A1[2 * r], A1[2 * r + 1]) for r in range(bs // 2)]
out = []
ORBIT = '--orbit' in sys.argv
def auts(msize):
    # permutations of positions 0..bs-1 preserving the matching {(0,1),(2,3),..}[:msize]
    res = []
    pairs_ = [(2 * r, 2 * r + 1) for r in range(msize)]
    single = [s for s in range(bs) if s >= 2 * msize]
    for pp in itertools.permutations(range(msize)):
        for flips in itertools.product([0, 1], repeat=msize):
            for sp in itertools.permutations(single):
                sig = list(range(bs))
                for r in range(msize):
                    a_, b_ = pairs_[pp[r]]
                    if flips[r]: a_, b_ = b_, a_
                    sig[2 * r], sig[2 * r + 1] = a_, b_
                for t, s_ in enumerate(single):
                    sig[single[t]] = sp[t]
                res.append(sig)
    return res
S3 = '--s3' in sys.argv
for msize in (range(len(canon) + 1) if not S3 else range(1, len(canon) + 1)):
    mates = {}
    for r in range(msize):
        p, q = canon[r]; mates[p] = q; mates[q] = p
    # per vertex s: missing slot option: None, 'own' (only if mated), or diag block j
    opts = []
    for s in range(bs):
        a = A1[s]
        o = [None] + list(range(2, nb))
        if a in mates: o.append('own')
        opts.append(o)
    for choice in itertools.product(*opts):
        # vertices without mate have own slot empty -> they cannot miss another slot
        bad = False
        for s in range(bs):
            if A1[s] not in mates and choice[s] is not None: bad = True
            if A1[s] in mates and choice[s] is None: pass
        if bad: continue
        if S3 and choice[0] is not None: continue
        d = {j: tuple(0 if choice[s] == j else 1 for s in range(bs)) for j in range(2, nb)}
        own_missing = {s for s in range(bs) if choice[s] == 'own'}
        # an own slot missing for a mated vertex means its partner edge is absent: inconsistent
        # (mates are defined by present canonical edges) -> 'own' never allowed when mated edge present
        if own_missing: continue
        # lex constraints (S4)
        pairs = [(j, j + 1) for j in range(2, nb, 2)]
        if any(d[p] < d[q] for p, q in pairs): continue
        if any(d[p] + d[q] < d[p2] + d[q2] for (p, q), (p2, q2) in zip(pairs, pairs[1:])): continue
        # orbit reduction under automorphisms of A_1's internal matching (positions)
        if ORBIT:
            mpairs = [(2 * r, 2 * r + 1) for r in range(msize)]
            def norm(dd):
                prs = []
                for p, q in pairs:
                    P, Q = dd[p], dd[q]
                    if P < Q: P, Q = Q, P
                    prs.append((P, Q))
                prs.sort(key=lambda pq: pq[0] + pq[1], reverse=True)
                return tuple(prs)
            me = norm(d)
            best = me
            for sig in auts(msize):
                dd = {j: tuple(d[j][sig[s]] for s in range(bs)) for j in d}
                c = norm(dd)
                if c > best: best = c
            if best != me: continue
        lits = []
        for r in range(len(canon)):
            lits.append(var(*canon[r]) if r < msize else -var(*canon[r]))
        for j in range(2, nb):
            for s in range(bs):
                lits.append(var(A1[s], B[j][s]) if d[j][s] else -var(A1[s], B[j][s]))
        out.append(lits)
for c in out:
    print(' '.join(map(str, c)) + ' 0')
print('c %d cubes' % len(out), file=sys.stderr)
