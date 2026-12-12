#!/usr/bin/env python3
"""hlayers.py t : for the inversion family (t = 0 mod 4), H = even-fiber subgraph on Z5 x Z_h (h=(t-2)/2):
(y,s) ~ (y+-1, s) and (y,s) ~ (y + g(d), s+d), g(d)=2 for d in [1,(h-3)/2] u {(h+1)/2}, g(-d) = -g(d).
Print alpha of H restricted to layer sets U (up to dihedral symmetry)."""
import sys, ctypes, os, itertools
t = int(sys.argv[1]); h = (t - 2) // 2
lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'libmis_big.dylib'))
g = {}
for d in range(1, h):
    if 1 <= d <= (h - 3) // 2 or d == (h + 1) // 2: g[d] = 2; g[h - d] = 3
for d in range(1, h): assert (g[d] + g[h - d]) % 5 == 0, d
def alpha(U):
    V = [(y, s) for y in U for s in range(h)]; n = len(V); idx = {v: i for i, v in enumerate(V)}
    A = (ctypes.c_ubyte * (n * n))()
    for (y, s) in V:
        nb = [((y + 1) % 5, s), ((y - 1) % 5, s)] + [((y + g[d]) % 5, (s + d) % h) for d in range(1, h)]
        for w in nb:
            if w in idx: A[idx[(y, s)] * n + idx[w]] = 1; A[idx[w] * n + idx[(y, s)]] = 1
    out = (ctypes.c_int * n)()
    return lib.find_indep(n, A, 0, out)
res = {}
for U in [(0,), (0, 1), (0, 2), (0, 1, 2), (0, 1, 3), (0, 1, 2, 3), (0, 1, 2, 3, 4)]:
    res[U] = alpha(U)
print(f"t={t} h={h} 2h+1={2*h+1}", ' '.join(f"{''.join(map(str,U))}:{a}" for U, a in res.items()),
      "| sums: 1+4:", res[(0,)] + res[(0,1,2,3)], " {01}+{234}:", res[(0,1)] + alpha((2,3,4)), " {02}+{134}:", res[(0,2)] + alpha((1,3,4)), " all:", res[(0,1,2,3,4)])
