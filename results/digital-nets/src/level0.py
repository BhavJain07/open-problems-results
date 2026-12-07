"""Generate all level-0 configurations (first rows c_j^(0)) of a binary digital
(t,m,s)-net, up to GL(m,2) and permutation of the s coordinates.

The first rows form an m x s matrix H whose every k = m-t columns are linearly
independent (embedded linear OA of strength k).  Up to GL(m,2), H is determined
by its kernel code K = ker(H) <= F2^s (dimension r' = s - rank H), and the
condition is that K has minimum distance >= k+1 (or K = 0).  A generator matrix
of K is an r' x s matrix whose columns form a multiset of s vectors of F2^{r'}
(zero allowed); the minimum-distance condition reads: every nonzero functional
f on F2^{r'} is nonzero on >= k+1 of the columns.  Multisets are enumerated
exhaustively and reduced modulo GL(r',2); column order is irrelevant because
the chains of a net can be permuted.

Usage: python3 level0.py t m s  > cfg.txt   (writes netsearch input)
"""
import sys
from itertools import product


def griesmer(n, r, d):
    tot = 0
    for i in range(r):
        tot += -(-d // (1 << i))
    return tot <= n


def gl_matrices(r):
    """all invertible r x r matrices over F2, as tuples of column images of basis vectors"""
    out = []
    N = 1 << r
    def rec(cols, spanset):
        if len(cols) == r:
            out.append(tuple(cols)); return
        for v in range(1, N):
            if v not in spanset:
                rec(cols + [v], spanset | {x ^ v for x in spanset})
    rec([], {0})
    return out


def apply(g, v):
    w = 0; i = 0
    while v:
        if v & 1: w ^= g[i]
        v >>= 1; i += 1
    return w


def parity(x):
    return bin(x).count('1') & 1


def multisets(types, size):
    # yields count vectors
    n = len(types)
    cnt = [0] * n
    def rec(i, left):
        if i == n - 1:
            cnt[i] = left; yield tuple(cnt); return
        for c in range(left, -1, -1):
            cnt[i] = c
            yield from rec(i + 1, left - c)
    yield from rec(0, size)


def kernel_codes(s, r, d):
    """multisets (count vectors over F2^r) with all nonzero functionals of weight >= d, mod GL(r)"""
    N = 1 << r
    funcs = list(range(1, N))
    # supp[f] = list of column types v with f.v = 1
    supp = {f: [v for v in range(N) if parity(f & v)] for f in funcs}
    G = gl_matrices(r)
    seen = set(); reps = []
    for cnt in multisets(list(range(N)), s):
        if all(sum(cnt[v] for v in supp[f]) >= d for f in funcs):
            # canonical form under GL(r): min over g of permuted count vector
            best = None
            for g in G:
                img = [0] * N
                for v in range(N):
                    img[apply(g, v)] = cnt[v]
                tup = tuple(img)
                if best is None or tup < best: best = tup
            if best not in seen:
                seen.add(best); reps.append(best)
    return reps


def dual_basis(cols, r, s):
    """columns: list of s ints in F2^r (generator of K as columns). Return H as s column
    vectors (ints, bit i = row i) spanning K^perp, i.e. rows of H are a basis of K^perp."""
    # K rows: row a = bits of column entries
    rows = []
    for a in range(r):
        row = 0
        for j, v in enumerate(cols):
            if (v >> a) & 1: row |= 1 << j
        rows.append(row)
    # dual: solve x . row_a = 0; Gaussian elimination
    piv = []
    red = []
    for row in rows:
        for (p, b) in zip(piv, red):
            if (row >> p) & 1: row ^= b
        if row:
            p = row.bit_length() - 1
            red = [b ^ row if (b >> p) & 1 else b for b in red]
            piv.append(p); red.append(row)
    free = [j for j in range(s) if j not in piv]
    basis = []
    for f in free:
        x = 1 << f
        for (p, b) in zip(piv, red):
            if (b >> f) & 1: x |= 1 << p
        basis.append(x)
    # H columns
    H = []
    for j in range(s):
        v = 0
        for i, b in enumerate(basis):
            if (b >> j) & 1: v |= 1 << i
        H.append(v)
    return H, len(basis)


def check_level0(H, k):
    """every k columns independent (brute force over subsets of size <= k via sums)"""
    from itertools import combinations
    s = len(H)
    for r in range(1, k + 1):
        for comb in combinations(range(s), r):
            x = 0
            for j in comb: x ^= H[j]
            if x == 0: return False
    return True


def main():
    t, m, s = map(int, sys.argv[1:4])
    k = m - t
    configs = []
    for r in range(max(0, s - m), s + 1):
        if r == 0:
            configs.append([1 << j for j in range(s)]); continue
        if not griesmer(s, r, k + 1):
            continue
        reps = kernel_codes(s, r, k + 1)
        sys.stderr.write(f"kernel dim {r}: {len(reps)} codes up to GL\n")
        for cnt in reps:
            cols = []
            for v, c in enumerate(cnt): cols += [v] * c
            H, rk = dual_basis(cols, r, s)
            assert rk == s - r and rk <= m
            configs.append(H)
    for H in configs:
        assert check_level0(H, k) if s <= 14 else True
    print(t, m, s)
    print(len(configs))
    for H in configs:
        print(' '.join(map(str, H)))
    sys.stderr.write(f"{len(configs)} level-0 configurations\n")


if __name__ == '__main__':
    main()
