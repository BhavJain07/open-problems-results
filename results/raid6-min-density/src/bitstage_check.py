#!/usr/bin/env python3
"""Independent re-check of stage 2 (bit assignment) using only GF(2) rank (no combinatorial criterion).

Input: file of permutation sets (one per line: k-2 permutations 'p0,...,p_{w-1}' separated by spaces);
sigma = (0 1 ... w-1) is added as a member, X_1 = I is implicit.
For each set, searches exhaustively for extra bits (r_i, c_i), c_i != tau_i(r_i), such that every
X_i + X_j (i<j, both non-identity) has full rank over GF(2). X_i and X_i + I are checked too.
Rows r_i distinct and columns c_i distinct are used only as a sound pre-filter
(equal rows => every row of X_i+X_j has even weight => all-ones vector is in the kernel; columns dually).
Usage: bitstage_check.py w cliques.txt [start] [step]
Prints the number of sets admitting a code and the first few codes found."""
import sys

def rank_full(rows, w):
    rows = list(rows)
    r = 0
    for bit in range(w):
        piv = None
        for i in range(r, w):
            if rows[i] >> bit & 1:
                piv = i; break
        if piv is None:
            return False
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(w):
            if i != r and rows[i] >> bit & 1:
                rows[i] ^= rows[r]
        r += 1
    return True

def mat(p, r, c):
    m = [1 << p[a] for a in range(len(p))]
    m[r] ^= 1 << c
    return m

def main():
    w = int(sys.argv[1]); fn = sys.argv[2]
    start = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    sigma = [(a + 1) % w for a in range(w)]
    I = [1 << a for a in range(w)]
    nsets = nwith = 0
    for ln, line in enumerate(open(fn)):
        if ln % step != start:
            continue
        perms = [sigma] + [list(map(int, t.split(','))) for t in line.split()]
        nsets += 1
        k1 = len(perms)
        # options per member: all (r, c) with X and X+I invertible
        opts = []
        for p in perms:
            o = []
            for r in range(w):
                for c in range(w):
                    if p[r] == c: continue
                    m = mat(p, r, c)
                    if rank_full(m, w) and rank_full([x ^ y for x, y in zip(m, I)], w):
                        o.append((r, c, m))
            opts.append(o)
        chosen = []
        found = []
        def dfs(i, rows, cols):
            if i == k1:
                found.append([(r, c) for r, c, _ in chosen]); return True
            for r, c, m in opts[i]:
                if rows >> r & 1 or cols >> c & 1: continue
                if all(rank_full([x ^ y for x, y in zip(m, m2)], w) for _, _, m2 in chosen):
                    chosen.append((r, c, m))
                    if dfs(i + 1, rows | 1 << r, cols | 1 << c):
                        return True
                    chosen.pop()
            return False
        if dfs(0, 0, 0):
            nwith += 1
            if nwith <= 3:
                print("CODE w=%d k=%d :" % (w, k1 + 1) + "".join(
                    " [%s;%d,%d]" % (",".join(map(str, p)), r, c) for p, (r, c) in zip(perms, found[0])))
        if nsets % 500 == 0:
            print("progress sets=%d with_code=%d" % (nsets, nwith), file=sys.stderr, flush=True)
    print("BITSTAGE w=%d file=%s part=%d/%d sets=%d sets_with_code=%d" % (w, fn, start, step, nsets, nwith))

main()
