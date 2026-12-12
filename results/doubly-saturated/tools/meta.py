#!/usr/bin/env python3
"""meta.py m k r s [m k r s ...]: tables of <a,b|a^m, b^k=a^s, b^-1ab=a^r>, element a^i b^j = i*k+j"""
import sys
a = list(map(int, sys.argv[1:]))
for q in range(0, len(a), 4):
    m, k, r, s = a[q:q+4]
    assert pow(r, k, m) == 1 % m and (s * (r - 1)) % m == 0
    n = m * k
    print(f"G meta(m={m},k={k},r={r},s={s}) {n}")
    for x in range(n):
        i, j = divmod(x, k); row = []
        for y in range(n):
            u, v = divmod(y, k); e = (i + u * pow(r, j, m)) % m; jj = j + v
            if jj >= k: jj -= k; e = (e + s) % m
            row.append(e * k + jj)
        print(' '.join(map(str, row)))
