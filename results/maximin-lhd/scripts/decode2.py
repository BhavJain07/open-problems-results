#!/usr/bin/env python3
"""decode2.py n solver_output -> design rows 'i a b' from X,Y vars of gen2.py"""
import sys
n = int(sys.argv[1]); true = set()
for line in open(sys.argv[2]):
    if line.startswith('v '): true.update(int(t) for t in line.split()[1:] if int(t) > 0)
X = lambda i,a: 1 + i*n + a; Y = lambda i,b: 1 + n*n + i*n + b
for i in range(n):
    a = [a for a in range(n) if X(i,a) in true]; b = [b for b in range(n) if Y(i,b) in true]
    assert len(a) == 1 and len(b) == 1; print(i, a[0], b[0])
