#!/usr/bin/env python3
"""MacWilliams transform: dual weight histogram (from macw) -> exact A_w of the CRC code.
usage: macw.py hist.txt r wmax   (r = number of check bits = dual dimension)"""
import sys
from math import comb
def main():
    fn, r, wmax = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    B = {}; n = None
    for line in open(fn):
        if line.startswith('#'):
            n = int(line.split()[1].split('=')[1]); continue
        j, c = line.split(); B[int(j)] = int(c)
    assert sum(B.values()) == 2**r, "histogram total != 2^r"
    for w in range(wmax + 1):
        tot = 0
        for j, c in B.items():
            K = sum((-1)**s * comb(j, s) * comb(n - j, w - s) for s in range(w + 1))
            tot += c * K
        assert tot % 2**r == 0
        print(f"A_{w} = {tot >> r}")
main()
