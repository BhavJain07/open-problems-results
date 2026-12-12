#!/usr/bin/env python3
"""lemmaC.py h1 h2 : for odd h in [h1,h2], h>=7, compute alpha of H restricted to the 4 layers {1,2,3,4}
(H: Z5 x Z_h, (y,s)~(y+-1,s), (y,s)~(y+2,s+d) for d in D=[1,p] u {p+2}, p=(h-3)/2) and check it is h+1.
Uses translation in s: some maximum independent set meets fiber 0, so
alpha = max_y 1 + alpha(H4 - N[(y,0)])."""
import sys, ctypes, os, time
lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'libmis_big.dylib'))
for h in range(int(sys.argv[1]), int(sys.argv[2]) + 1, 2):
    t0 = time.time(); p = (h - 3) // 2; D = set(range(1, p + 1)) | {p + 2}
    V = [(y, s) for y in (1, 2, 3, 4) for s in range(h)]; n = len(V); idx = {v: i for i, v in enumerate(V)}
    A = (ctypes.c_ubyte * (n * n))()
    def adj(u, v):
        (y, s), (z, r) = u, v
        if s == r: return abs(y - z) == 1
        if (z - y) % 5 == 2: return (r - s) % h in D
        if (y - z) % 5 == 2: return (s - r) % h in D
        return False
    for i in range(n):
        for j in range(n):
            if i != j and adj(V[i], V[j]): A[i * n + j] = 1
    out = (ctypes.c_int * n)(); mask = (ctypes.c_ubyte * n)(); best = 0
    for y in (1, 2, 3, 4):
        v0 = idx[(y, 0)]
        for i in range(n): mask[i] = 0 if (i == v0 or A[v0 * n + i]) else 1
        best = max(best, 1 + lib.find_indep_in(n, A, mask, 0, out))
    print(f"h={h} t={2*h+2} alpha_4layers={best} {'OK' if best == h + 1 else 'FAIL'} {time.time()-t0:.1f}s", flush=True)
