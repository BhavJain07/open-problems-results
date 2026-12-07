#!/usr/bin/env python3
"""Independent checker #1 (pure Python, exact Fractions) for the C_2(ABBB) <= 8/5 certificate.

Certificate file format (cert_ABBB.csv), one potential per line:
    kind,pattern,value
kind is 'H' (a 4-row x 3-column block) or 'V' (a 3-row x 4-column block); pattern is the block
written row by row with letters A/B (rows separated by '/'); value is a rational 'p/q'.
Missing blocks have potential 0.

Claim verified: for every 4x4 block X over {A,B},
    obj(X) + H(left 3 columns of X) - H(right 3 columns of X)
           + V(top 3 rows of X)    - V(bottom 3 rows of X)   <= 8/5,
where obj(X) is the number of (start, direction) pairs, out of the 8 directions, such that
ABBB is read inside X starting at the unique start cell from which the word fits in X.
Summing over all translates of a torus, the H and V terms telescope, and every appearance of
ABBB in the torus is counted exactly once, so count <= 8/5 * (#cells).
"""
import sys
from fractions import Fraction
from itertools import product

WORD = "ABBB"
BOUND = Fraction(8, 5)


def load(path):
    H, V = {}, {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or line.startswith('kind'):
                continue
            kind, pat, val = line.split(',')
            (H if kind == 'H' else V)[pat] = Fraction(val)
    return H, V


def block(rows, r0, r1, c0, c1):
    return '/'.join(''.join(rows[r][c0:c1]) for r in range(r0, r1))


def obj(rows):
    n = 0
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == dc == 0:
                continue
            # unique start so that all 4 cells lie in the 4x4 block
            r = 3 if dr < 0 else 0
            c = 3 if dc < 0 else 0
            starts_r = [r] if dr else range(4)
            starts_c = [c] if dc else range(4)
            # word lies entirely in block only if the line spans; for dr == 0 any row works,
            # we fix the first admissible start in row-major order (row 0 / column 0)
            sr, sc = starts_r[0], starts_c[0]
            s = ''.join(rows[sr + i * dr][sc + i * dc] for i in range(4))
            n += (s == WORD)
    return n


def main():
    H, V = load(sys.argv[1] if len(sys.argv) > 1 else 'cert_ABBB.csv')
    worst = None
    tight = 0
    for letters in product('AB', repeat=16):
        rows = [letters[4 * i:4 * i + 4] for i in range(4)]
        val = (obj(rows)
               + H.get(block(rows, 0, 4, 0, 3), 0) - H.get(block(rows, 0, 4, 1, 4), 0)
               + V.get(block(rows, 0, 3, 0, 4), 0) - V.get(block(rows, 1, 4, 0, 4), 0))
        if worst is None or val > worst:
            worst = val
        if val == BOUND:
            tight += 1
    print(f'checked 65536 blocks; max LHS = {worst}; tight blocks = {tight}')
    print('CERTIFICATE VALID' if worst <= BOUND else 'CERTIFICATE INVALID')
    return 0 if worst <= BOUND else 1


if __name__ == '__main__':
    sys.exit(main())
