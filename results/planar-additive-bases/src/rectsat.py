#!/usr/bin/env python3
"""Build CNF for 'rectangle [0,sx]x[0,sy] has a planar additive basis of size <= k'.
Usage: rectsat.py sx sy k out.cnf [--nolex] [--lemmas FILE]
Forced points (0,0),(1,0),(0,1) (Lemma: (0,0),(1,0),(0,1) have unique decompositions
0+0, 0+(1,0), 0+(0,1) in Z^2_{>=0}). Domain = R (admissibility: A cap R suffices).
For squares, lex-leader on the transposition (x,y)->(y,x)."""
import sys, json
from pab import encode, rect

def build(sx, sy, k, lex=True, lemmas=None):
    D = rect(sx, sy); T = D
    forced = [(0, 0)] + ([(1, 0)] if sx >= 1 else []) + ([(0, 1)] if sy >= 1 else [])
    perms = []
    if lex and sx == sy:
        perms.append({p: (p[1], p[0]) for p in D})
    # order: row by row from the bottom (row-major by y)
    order = sorted(D, key=lambda p: (p[1], p[0]))
    L = []
    if lemmas:
        # lemma (i,j,m): |A cap [0,i]x[0,j]| >= m  (needs k(i,j) >= m certified)
        for (i, j, m) in lemmas:
            if i <= sx and j <= sy and (i, j) != (sx, sy):
                L.append(([p for p in D if p[0] <= i and p[1] <= j], m))
    cnf, X = encode(D, T, k, order=order, lemmas=L, perms=perms, forced=forced)
    return cnf

if __name__ == "__main__":
    sx, sy, k = map(int, sys.argv[1:4]); out = sys.argv[4]
    lex = "--nolex" not in sys.argv
    lem = None
    if "--lemmas" in sys.argv:
        lem = json.load(open(sys.argv[sys.argv.index("--lemmas") + 1]))
    cnf = build(sx, sy, k, lex, lem)
    cnf.write(out, cnf.write_comments)
    print(out, cnf.nv, len(cnf.clauses))
