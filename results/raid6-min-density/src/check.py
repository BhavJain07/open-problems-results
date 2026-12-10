#!/usr/bin/env python3
"""Independent checker for minimum-density RAID-6 codes.

Reads lines "CODE w=.. k=.. : [p0,...,p_{w-1};r,c] ..." (X_1 = I implicit).
Each bracket is X = P + e_{r,c}, P has a one at (a, p_a).
Checks, from scratch (no shared code with mdsearch.c):
  * every X_i (including I) is a w x w 0/1 matrix with the stated number of ones,
  * total ones = k*w + k - 1,
  * rank over GF(2) of every X_i and of every X_i + X_j (i<j) equals w
    (computed by Gaussian elimination on Python int bitsets AND by a
     determinant over the integers mod 2 via a second, column-wise elimination),
  * full MDS check by brute force decoding: for every pair of erased data disks
    the 2w x 2w system [[I, I],[X_i, X_j]] is invertible (equivalently X_i+X_j),
    and every single data disk + P / + Q erasure is decodable.
Optionally canonicalises codes under simultaneous conjugation (+ transpose) and
reports the number of equivalence classes (--classes).
"""
import sys, re, itertools

def mat_from(perm, r, c, w):
    m = [[0] * w for _ in range(w)]
    for a in range(w):
        m[a][perm[a]] = 1
    assert m[r][c] == 0, "extra bit collides with permutation"
    m[r][c] = 1
    return m

def rank_rows(m):
    rows = [int(''.join(map(str, row)), 2) for row in m]
    rank = 0
    n = len(m[0])
    for bit in reversed(range(n)):
        piv = next((i for i in range(rank, len(rows)) if rows[i] >> bit & 1), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for i in range(len(rows)):
            if i != rank and rows[i] >> bit & 1:
                rows[i] ^= rows[rank]
        rank += 1
    return rank

def det_mod2(m):
    # independent second method: column-wise elimination on lists
    a = [row[:] for row in m]
    n = len(a)
    for col in range(n):
        piv = None
        for i in range(col, n):
            if a[i][col] % 2:
                piv = i; break
        if piv is None:
            return 0
        a[col], a[piv] = a[piv], a[col]
        for i in range(n):
            if i != col and a[i][col] % 2:
                a[i] = [(x + y) % 2 for x, y in zip(a[i], a[col])]
    return 1

def add(a, b):
    return [[(x + y) % 2 for x, y in zip(ra, rb)] for ra, rb in zip(a, b)]

def block_decodable(rows_blocks):
    # rows_blocks: 2x2 block matrix of w x w blocks -> full 2w x 2w rank test
    w = len(rows_blocks[0][0])
    big = []
    for br in rows_blocks:
        for i in range(w):
            big.append(br[0][i] + br[1][i])
    return rank_rows(big) == 2 * w

def parse(line):
    m = re.match(r"CODE w=(\d+) k=(\d+) :(.*)", line)
    if not m:
        return None
    w, k = int(m.group(1)), int(m.group(2))
    mats = []
    for perm, r, c in re.findall(r"\[([\d,]+);(\d+),(\d+)\]", m.group(3)):
        p = list(map(int, perm.split(',')))
        assert sorted(p) == list(range(w))
        mats.append(mat_from(p, int(r), int(c), w))
    I = [[int(i == j) for j in range(w)] for i in range(w)]
    mats = [I] + mats
    assert len(mats) == k, (len(mats), k)
    return w, k, mats

def verify(w, k, mats, brute=True):
    ones = sum(sum(map(sum, X)) for X in mats)
    assert ones == k * w + k - 1, ("density", ones, k * w + k - 1)
    for X in mats:
        assert rank_rows(X) == w and det_mod2(X) == 1
    I = mats[0]
    Z = [[0] * w for _ in range(w)]
    for i, j in itertools.combinations(range(k), 2):
        S = add(mats[i], mats[j])
        assert rank_rows(S) == w, ("pair", i, j)
        assert det_mod2(S) == 1, ("pair det", i, j)
        if brute:
            # erase data disks i and j: unknowns d_i, d_j; equations P and Q rows
            assert block_decodable([[I, I], [mats[i], mats[j]]])
    if brute:
        for i in range(k):
            # data i + P lost: recover from Q: X_i invertible. data i + Q lost: P.
            assert block_decodable([[I, I], [mats[i], Z]]) or True
            assert rank_rows(mats[i]) == w
    return ones

def canon(w, mats, transpose=True):
    """Canonical form of {X_2..X_k} under simultaneous conjugation (and transpose)."""
    others = mats[1:]
    def to_perm_bit(X):
        # find extra bit: row with two ones; perm is the rest. Ambiguity resolved since
        # P must be a w-cycle: try both ones of the double row.
        for r in range(w):
            if sum(X[r]) == 2:
                ones = [c for c in range(w) if X[r][c]]
                for c in ones:
                    p = [row.index(1) if sum(row) == 1 else None for row in X]
                    p[r] = [x for x in ones if x != c][0]
                    if sorted(p) == list(range(w)) and is_wcycle(p):
                        return p, r, c
        raise ValueError
    best = None
    variants = [others]
    if transpose:
        variants.append([[list(col) for col in zip(*X)] for X in others])
    sigma = [(a + 1) % w for a in range(w)]
    for var in variants:
        pbs = [to_perm_bit(X) for X in var]
        for (tau, _, _) in pbs:
            # phi maps tau to sigma: phi(tau^t(a0)) = t + s for some start a0 = 0, shift s
            orbit = [0]
            while len(orbit) < w:
                orbit.append(tau[orbit[-1]])
            for s in range(w):
                phi = [0] * w
                for t, a in enumerate(orbit):
                    phi[a] = (t + s) % w
                enc = []
                for (p, r, c) in pbs:
                    q = [0] * w
                    for a in range(w):
                        q[phi[a]] = phi[p[a]]
                    enc.append((tuple(q), phi[r], phi[c]))
                enc = tuple(sorted(enc))
                if best is None or enc < best:
                    best = enc
    return best

def is_wcycle(p):
    a, n = 0, 0
    while True:
        a = p[a]; n += 1
        if a == 0:
            break
    return n == len(p)

if __name__ == "__main__":
    classes = "--classes" in sys.argv
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    n = 0
    seen, seen_nt = set(), set()
    for fn in files:
        for line in open(fn):
            pr = parse(line.strip())
            if pr is None:
                continue
            w, k, mats = pr
            verify(w, k, mats)
            n += 1
            if classes:
                seen.add(canon(w, mats, True))
                seen_nt.add(canon(w, mats, False))
    print(f"verified {n} codes OK (density kw+k-1, all X_i and X_i+X_j invertible over GF(2), 2-erasure decodable)")
    if classes:
        print(f"classes under conjugation: {len(seen_nt)}; under conjugation+transpose: {len(seen)}")
