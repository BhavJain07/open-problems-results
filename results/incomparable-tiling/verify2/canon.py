#!/usr/bin/env python3
"""Canonicalise a sets file written by antixc -s (types sorted within a line, lines sorted)."""
import sys
L = []
for l in open(sys.argv[1]):
    p = l.split()
    if not p:
        continue
    ts = sorted(tuple(map(int, t.split("x"))) for t in p[1:])
    L.append("%s %s" % (p[0], " ".join("%dx%dx%d" % t for t in ts)))
print("\n".join(sorted(L)))
