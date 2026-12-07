#!/usr/bin/env python3
"""Independent witness check: does g(x) divide c(x) = sum x^p ?
Plain long division on Python integers (no residue tables, no field arithmetic).
usage: verify.py WIDTH G_FULL_HEX p1 p2 ...   (G_FULL_HEX includes the x^WIDTH term)
   or: verify.py --koopman WIDTH KOOPMAN_HEX p1 p2 ..."""
import sys
def polymod(c, g):
    dg = g.bit_length() - 1
    while c and c.bit_length() - 1 >= dg:
        c ^= g << (c.bit_length() - 1 - dg)
    return c
def main(a):
    if a[0] == '--koopman':
        w = int(a[1]); g = (int(a[2], 16) << 1) | 1; pos = a[3:]
    else:
        w = int(a[0]); g = int(a[1], 16); pos = a[2:]
    assert g.bit_length() - 1 == w
    ps = sorted(int(p) for p in pos)
    assert len(set(ps)) == len(ps)
    # sum of x^p mod g, each term by square-and-multiply on plain integers
    def mulmod(a, b):
        r = 0
        while b:
            if b & 1: r ^= a
            b >>= 1; a <<= 1
        return polymod(r, g)
    def xpow(e):
        r, b = 1, polymod(2, g)
        while e:
            if e & 1: r = mulmod(r, b)
            b = mulmod(b, b); e >>= 1
        return r
    r = 0
    for p in ps: r ^= xpow(p)
    if ps[-1] < 20000:   # second, direct check: long division of the full codeword
        c = 0
        for p in ps: c |= 1 << p
        assert polymod(c, g) == r
    span = ps[-1] - ps[0]
    print(f"g=0x{g:x} weight={len(ps)} degree(span)={span} codeword_len={span+1} dataword_len={span+1-w} "
          f"remainder={'0  OK: undetected error pattern' if r == 0 else hex(r)+'  FAIL'}")
    return r == 0
if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1:]) else 1)
