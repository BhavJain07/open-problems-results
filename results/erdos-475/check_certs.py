#!/usr/bin/env python3
"""Independent certificate checker for Erdos #475 (Graham's rearrangement).

Certificate lines:  p t nodes a_1 a_2 ... a_t
(lines starting with FAIL, or otherwise malformed, are reported as errors).

For each line we check, from the definition only:
  * a_i are distinct elements of {1..p-1}, exactly t of them;
  * the partial sums a_1+...+a_k mod p (k=1..t) are pairwise distinct
    (Graham); additionally we record whether the proper partial sums are
    nonzero (strong / Alspach form).
With --cover we also check orbit coverage: the sets A={a_i} are grouped into
orbits under A -> cA (c in Z_p^*), using our own canonical form (the
lexicographically smallest sorted tuple in the orbit), and
  sum over distinct orbits of |orbit| == C(p-1, t)
for every t present, i.e. every t-subset of Z_p\\{0} is a multiple cA of
some certified set A (cA inherits the valid ordering c*a_1,...,c*a_t).
"""
import sys
from math import comb
from collections import defaultdict


def canon(s, p):
    best = None
    orbit = set()
    for c in range(1, p):
        img = tuple(sorted((c * x) % p for x in s))
        orbit.add(img)
        if best is None or img < best:
            best = img
    return best, len(orbit)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    cover = '--cover' in sys.argv
    nlines = 0
    nstrong = 0
    errors = 0
    seen = defaultdict(dict)  # (p,t) -> canon -> orbit size
    for fn in args:
        with open(fn) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                if parts[0] == 'FAIL':
                    print('FAIL line:', line)
                    errors += 1
                    continue
                v = list(map(int, parts))
                p, t, ords = v[0], v[1], v[3:]
                ok = len(ords) == t and len(set(ords)) == t and all(1 <= a < p for a in ords)
                sums = []
                s = 0
                for a in ords:
                    s = (s + a) % p
                    sums.append(s)
                ok = ok and len(set(sums)) == t
                if not ok:
                    print('INVALID:', line)
                    errors += 1
                    continue
                nlines += 1
                if all(x != 0 for x in sums[:-1]):
                    nstrong += 1
                if cover:
                    c, osz = canon(ords, p)
                    seen[(p, t)][c] = osz
    print(f'lines_valid={nlines} strong={nstrong} errors={errors}')
    if cover:
        for (p, t) in sorted(seen):
            tot = sum(seen[(p, t)].values())
            b = comb(p - 1, t)
            print(f'p={p} t={t} orbits={len(seen[(p, t)])} covered={tot} binom={b} '
                  f'{"COVER_OK" if tot == b else "COVER_INCOMPLETE"}')
            if tot != b:
                errors += 1
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
