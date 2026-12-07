#!/usr/bin/env python3
"""Stretch families for 2-D incomparable square tilings.

Given a tiling of the n x n square, duplicating column c and row r t times
gives a tiling of the (n+t) x (n+t) square in which tile i has width
w_i + t*[x_i <= c < x_i + w_i] and height h_i + t*[y_i <= r < y_i + h_i].
All side lengths are then of the form const + t*slope with slope in {0,1}
and 0 < const <= n, and every comparison between two such quantities (or
their min/max) is decided identically for all t >= n.  Hence if the tiles
are pairwise incomparable for t = 0, 1, ..., n+1 they are pairwise
incomparable for every t >= 0, giving a tiling of every square of side >= n.

Usage: stretch.py n FILE   (reads SOLUTION lines from inc2 output)
Prints, for the first tiling admitting one, a valid (c, r) and the family.
"""
import itertools
import re
import sys


def incomparable_all(sizes):
    s = [tuple(sorted(z)) for z in sizes]
    for (a1, b1), (a2, b2) in itertools.combinations(s, 2):
        if not ((a1 < a2 and b1 > b2) or (a1 > a2 and b1 < b2)):
            return False
    return True


def families(n, tiles):
    out = []
    for c in range(n):
        for r in range(n):
            u = [1 if x <= c < x + w else 0 for (x, y, w, h) in tiles]
            v = [1 if y <= r < y + h else 0 for (x, y, w, h) in tiles]
            if all(incomparable_all([(w + t * ui, h + t * vi) for (x, y, w, h), ui, vi in zip(tiles, u, v)])
                   for t in range(0, n + 2)):
                out.append((c, r, u, v))
    return out


def main():
    n = int(sys.argv[1])
    pat = re.compile(r"\((\d+),(\d+);(\d+),(\d+)\)")
    found = 0
    for line in open(sys.argv[2]):
        if not line.startswith("SOLUTION") or ("n=%d " % n) not in line:
            continue
        tiles = [tuple(map(int, t)) for t in pat.findall(line)]
        fam = families(n, tiles)
        if fam:
            c, r, u, v = fam[0]
            print("STRETCHABLE n=%d c=%d r=%d (%d valid (c,r) pairs)" % (n, c, r, len(fam)))
            # family in terms of N = n + t
            desc = []
            for (x, y, w, h), ui, vi in zip(tiles, u, v):
                X = "%d" % x if x <= c else "N-%d" % (n - x)
                Y = "%d" % y if y <= r else "N-%d" % (n - y)
                Wd = "N-%d" % (n - w) if ui else "%d" % w
                Hd = "N-%d" % (n - h) if vi else "%d" % h
                desc.append("(%s,%s;%s,%s)" % (X, Y, Wd, Hd))
            print("FAMILY valid for all N >=", n, ":", " ".join(desc))
            print("  tiling:", line.strip())
            found = 1
            break
    if not found:
        print("NO stretchable tiling among the tilings given for n=%d" % n)


if __name__ == "__main__":
    main()
