#!/usr/bin/env python3
"""cay2edges.py groups.txt groupname S(comma) -> edge list of Cay(G,S): x~y iff x^-1 y in S"""
import sys
f, name, S = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')]
lines = open(f).read().split('\n'); i = 0; T = None
while i < len(lines):
    p = lines[i].split()
    if p and p[0] == 'G':
        n = int(p[2])
        if p[1] == name:
            T = [list(map(int, lines[i + 1 + r].split())) for r in range(n)]; break
        i += n + 1
    else: i += 1
n = len(T); E = {(min(x, T[x][s]), max(x, T[x][s])) for x in range(n) for s in S}
print(n, len(E))
for e in sorted(E): print(*e)
