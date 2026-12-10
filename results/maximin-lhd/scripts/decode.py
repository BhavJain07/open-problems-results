#!/usr/bin/env python3
"""decode.py n solver_output -> design rows 'i a b' (from z variables)"""
import sys
n = int(sys.argv[1]); true = set()
for line in open(sys.argv[2]):
    if line.startswith('v '):
        true.update(int(t) for t in line.split()[1:] if int(t) > 0)
pts = []
for v in range(1, n**3+1):
    if v in true:
        x = v-1; pts.append((x//(n*n), (x//n)%n, x%n))
for p in pts: print(*p)
