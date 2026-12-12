#!/usr/bin/env python3
"""invfam.py t : edge list of the conjectured family for t = 0 mod 4, t >= 12.
G = Z5 x| Z_k (k = t-2), b^-1 a b = a^-1, element a^i b^j (vertex i*k+j); Cay(G,S), x~y iff x^-1 y in S,
S = {a, a^-1} u {a^{c(j)} b^j : 1 <= j <= k-1} with
  c(j) = 0 (j odd);  c(j) = 2 for even j in [2, k/2-3] u {k/2+1};  c(j) = 3 for j in {k/2-1} u [k/2+3, k-2]."""
import sys
t = int(sys.argv[1]); k = t - 2; assert t % 4 == 0 and t >= 12
h = k // 2
def c(j):
    if j % 2: return 0
    if 2 <= j <= h - 3 or j == h + 1: return 2
    return 3
def mul(x, y):
    (i, j), (u, v) = divmod(x, k), divmod(y, k)
    return ((i + u * (-1) ** j) % 5) * k + (j + v) % k
S = [1 * k, 4 * k] + [c(j) * k + j for j in range(1, k)]
# inverse-closure check
inv = {}
n = 5 * k
for x in range(n):
    for y in range(n):
        if mul(x, y) == 0: inv[x] = y
assert all(inv[s] in S for s in S), "S not inverse-closed"
E = {(min(x, mul(x, s)), max(x, mul(x, s))) for x in range(n) for s in S}
print(n, len(E))
for e in sorted(E): print(*e)
