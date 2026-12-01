#!/usr/bin/env python3
"""Independent checker: brute-force evaluation of Eq677 and Eq255 on a Cayley table T[x][y] = x*y."""
import sys

def check677(T):
    n = len(T)
    for x in range(n):
        for y in range(n):
            if T[y][T[x][T[T[y][x]][y]]] != x:
                return False
    return True

def check255(T):
    """return list of points where 255 fails (x != ((x*x)*x)*x)"""
    n = len(T)
    return [x for x in range(n) if T[T[T[x][x]][x]][x] != x]

if __name__ == '__main__':
    rows = [list(map(int, l.split())) for l in open(sys.argv[1]) if l.strip()]
    n = len(rows)
    assert all(len(r) == n and all(0 <= v < n for v in r) for r in rows)
    print('n', n, 'eq677', check677(rows), 'eq255 fails at', check255(rows))
