#!/usr/bin/env python3
"""Independent re-implementation of stage 1 (candidate type sets), written
separately from antixc.c and using a different enumeration order.

A candidate set for the container W x H x D is a set S of sorted types
(a<=b<=c) such that every type has a placement in the container, no type is
the container's own type, the types are pairwise incomparable (neither fits in
the other, over all axis permutations), and the volumes sum to W*H*D.

Order: types in increasing lexicographic order of (a,b,c) (antixc.c uses
decreasing volume).  Cuts: skip a type whose volume exceeds the remaining
volume R; cut when the allowed types after the current position have total
volume < R.  Both are sound (they remove only branches whose completions
cannot reach volume exactly R).

Usage: enum2.py W H D [--nocut] -> prints one canonical line per set, sorted.
--nocut disables the suffix-volume cut (for testing that cut on small boxes).
"""
import itertools
import sys


def fits(p, q):
    return any(all(x <= y for x, y in zip(perm, q)) for perm in itertools.permutations(p))


NOCUT = "--nocut" in sys.argv


def main():
    W, H, D = (int(a) for a in sys.argv[1:4])
    cont = (W, H, D)
    M = max(cont)
    types = []
    for a in range(1, M + 1):
        for b in range(a, M + 1):
            for c in range(b, M + 1):
                t = (a, b, c)
                if fits(t, cont) and sorted(t) != sorted(cont):
                    types.append(t)
    n = len(types)
    vol = [a * b * c for a, b, c in types]
    # incomparable-with masks (as python ints); bit j set if j incomparable with i
    inc = []
    for i in range(n):
        m = 0
        for j in range(n):
            if not fits(types[i], types[j]) and not fits(types[j], types[i]):
                m |= 1 << j
        inc.append(m)
    out = []
    target = W * H * D

    def rec(start, R, allowed, chosen):
        if R == 0:
            out.append(tuple(sorted(types[i] for i in chosen)))
            return
        total = 0
        j = start
        m = allowed >> start
        while m:
            if m & 1:
                total += vol[j]
            m >>= 1
            j += 1
        if total < R and not NOCUT:
            return
        m = allowed >> start
        j = start
        while m:
            if m & 1 and vol[j] <= R:
                chosen.append(j)
                rec(j + 1, R - vol[j], allowed & inc[j], chosen)
                chosen.pop()
            m >>= 1
            j += 1

    rec(0, target, (1 << n) - 1, [])
    lines = sorted("%d %s" % (len(s), " ".join("%dx%dx%d" % t for t in s)) for s in out)
    for line in lines:
        print(line)
    print("# W=%d H=%d D=%d types=%d sets=%d" % (W, H, D, n, len(lines)), file=sys.stderr)


if __name__ == "__main__":
    main()
