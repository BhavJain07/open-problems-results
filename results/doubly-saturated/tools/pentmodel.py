#!/usr/bin/env python3
"""pentmodel.py k r c1,c2,...,c_{k-1} : edge list of the pentagon-fibred Cayley graph on
G = Z5 x|_r Z_k (b^-1 a b = a^r), S = {a^{+-1}} u {a^{c_l} b^l}, written in coordinates
(y, j) in Z5 x Z_k, vertex id = 5*j + y, where the group element a^i b^j has y = r^{-j} i:
   (y, j) ~ (y +- 1, j)                           [fibre j is a 5-cycle]
   (y, j) ~ (r^{-l} (y + c_l), j + l)  (l = 1..k-1) [one perfect matching per pair of fibres]
Independent of groups.py; checks that the edge relation is symmetric (inverse-closed S)."""
import sys
k, r = int(sys.argv[1]), int(sys.argv[2]); c = [None] + [int(x) for x in sys.argv[3].split(',')]
assert len(c) == k and pow(r, k, 5) == 1
ri = pow(r, -1, 5)
def nb(y, j):
    out = [((y + 1) % 5, j), ((y - 1) % 5, j)]
    for l in range(1, k): out.append(((pow(ri, l, 5) * (y + c[l])) % 5, (j + l) % k))
    return out
E = set()
for j in range(k):
    for y in range(5):
        for (z, i) in nb(y, j):
            assert (y, j) in nb(z, i), "not symmetric"
            u, v = 5 * j + y, 5 * i + z
            E.add((min(u, v), max(u, v)))
print(5 * k, len(E))
for e in sorted(E): print(*e)
