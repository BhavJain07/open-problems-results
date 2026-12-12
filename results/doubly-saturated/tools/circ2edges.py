#!/usr/bin/env python3
"""circ2edges.py n d1 d2 ... -> edge list of Circ(n, D) on stdout ("n m" header)."""
import sys
n = int(sys.argv[1]); D = {int(x) % n for x in " ".join(sys.argv[2:]).split()}
C = D | {(-d) % n for d in D}
E = sorted({(min(u, (u + c) % n), max(u, (u + c) % n)) for u in range(n) for c in C if c})
print(n, len(E))
for u, v in E: print(u, v)
