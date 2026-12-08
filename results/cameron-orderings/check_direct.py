#!/usr/bin/env python3
"""Independent cross-check: count compatible orderings of F_q^n directly from
the definition, without the hyperplane recursion used in search.py.

For every dimension k (1 <= k < n) and every k-subspace U, the sequence of
elements of U (in the order being built) must have the same "linear relation
pattern" as every other k-subspace; the common pattern for dimension k is
learnt lazily from whichever subspace first reaches each prefix length.
Matching patterns <=> the order-preserving bijection is linear.

Orbit representatives under GL(n,q): the first n independent vectors, in
order, are the standard basis. Prime q only (vectors are tuples mod q).
Usage: check_direct.py q n
"""
import sys
from itertools import product

def main():
    q, n = int(sys.argv[1]), int(sys.argv[2])
    vecs = list(product(range(q), repeat=n))
    idx = {v: i for i, v in enumerate(vecs)}
    N = len(vecs)
    add = lambda u, v: tuple((a + b) % q for a, b in zip(u, v))
    mul = lambda c, v: tuple((c * a) % q for a in v)

    def span(gens):
        s = {tuple([0] * n)}
        for g in gens:
            s = {add(x, mul(c, g)) for x in s for c in range(q)}
        return frozenset(s)

    # all subspaces of dimension 1..n-1, by brute-force closure
    subs = set()
    frontier = {span([])}
    for k in range(1, n):
        nxt = set()
        for S in frontier:
            for v in vecs:
                if v not in S:
                    nxt.add(span(list(S) + [v]) if False else frozenset(
                        {add(x, mul(c, v)) for x in S for c in range(q)}))
        subs |= {(k, S) for S in nxt}
        frontier = nxt
    subs = sorted(subs, key=lambda t: (t[0], sorted(t[1])))
    dimof = [k for k, S in subs]
    member = [[] for _ in range(N)]
    for j, (k, S) in enumerate(subs):
        for v in S:
            member[idx[v]].append(j)

    def coords(basis, y):
        """coefficients of y in terms of basis (list of tuples), or None."""
        # brute force over q^len(basis) combinations (small cases only)
        for c in product(range(q), repeat=len(basis)):
            s = tuple([0] * n)
            for a, b in zip(c, basis):
                s = add(s, mul(a, b))
            if s == y:
                return c
        return None

    pattern = {k: [] for k in range(1, n)}  # lazily learnt patterns
    cnt = [0] * len(subs)
    bas = [[] for _ in subs]
    used = [False] * N
    std = [tuple(1 if i == j else 0 for i in range(n)) for j in range(n)]
    total = [0]

    def rec(depth, gbasis):
        if depth == N:
            total[0] += 1
            return
        gsp = span(gbasis)
        cands = [v for v in vecs if v in gsp and not used[idx[v]]]
        if len(gbasis) < n:
            cands.append(std[len(gbasis)])
        for y in cands:
            iy = idx[y]
            changes = []  # (j, learnt?) for undo
            good = True
            for j in member[iy]:
                c = coords(bas[j], y)
                k = dimof[j]
                pat = pattern[k]
                m = cnt[j]
                learnt = False
                if m == len(pat):
                    pat.append(c); learnt = True
                elif pat[m] != c:
                    good = False
                if good:
                    cnt[j] += 1
                    if c is None:
                        bas[j].append(y)
                    changes.append((j, learnt, c is None))
                else:
                    break
            if good:
                used[iy] = True
                rec(depth + 1, gbasis + [y] if y not in gsp else gbasis)
                used[iy] = False
            for j, learnt, newb in reversed(changes):
                cnt[j] -= 1
                if newb:
                    bas[j].pop()
                if learnt:
                    pattern[dimof[j]].pop()
    rec(0, [])
    gl = 1
    for i in range(n):
        gl *= q ** n - q ** i
    print(f"q={q} n={n}: orbits={total[0]} orders={total[0]*gl}")

if __name__ == "__main__":
    main()
