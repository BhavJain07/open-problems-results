#!/usr/bin/env python3
"""Enumerate isomorphism classes of 5-letter words (>=2 distinct letters),
compute C_1 via Halberstam-Schildkraut Prop. 3.1, and mark the status given
in their Section 6.2."""
from fractions import Fraction as Fr
from itertools import product


def canon(w):
    m = {}
    return ''.join(m.setdefault(ch, 'ABCDE'[len(m)]) for ch in w)


def cls(w):
    return min(canon(w), canon(w[::-1]))


def C1(w):
    l = len(w)
    pal = lambda s: s == s[::-1]
    cl = max(k for k in range(1, l + 1) if pal(w[:k]))
    cr = max(k for k in range(1, l + 1) if pal(w[l - k:]))
    crep = max([k for k in range(0, l) if w[:k] == w[l - k:]])
    if pal(w):
        return Fr(2, l - crep)
    return max(Fr(1, l - crep), 1 / (l - Fr(cl + cr, 2)))


KNOWN_STACK = ['ABABA', 'ABABC', 'ABACA', 'ABACD', 'ABCBA', 'ABCBD', 'ABCDA', 'ABCDE',
               'AABBA', 'AABCC', 'AABAA', 'ABCAB', 'AABCB', 'ABBAC']
KNOWN_NOT = ['ABBBB', 'BABBB']


def classes():
    seen = {}
    for t in product('ABCDE', repeat=5):
        w = ''.join(t)
        if len(set(w)) < 2:
            continue
        seen.setdefault(cls(w), w)
    return sorted(seen)


if __name__ == '__main__':
    cs = classes()
    ks = {cls(w) for w in KNOWN_STACK}
    kn = {cls(w) for w in KNOWN_NOT}
    print(len(cs), 'classes')
    und = []
    for c in cs:
        st = 'stack' if c in ks else 'NOT' if c in kn else '???'
        if st == '???':
            und.append(c)
        print(c, 'C1 =', C1(c), ' 3C1 =', 3 * C1(c), st)
    print(len(und), 'undecided:', ' '.join(und))
