#!/usr/bin/env python3
"""Build search instances for the generic orbit-factor DFS (osearch.cpp).

A family is a group H acting on the vertex set V of K_{2n} so that the 1-factorization is
{h F0 : h in H} plus (optionally) one H-invariant factor M.  The search builds the base
factor F0 pair by pair.  Instance file format (all integers):
  V                      number of vertices
  P  (P pairs)           pre-placed edges of F0 (e.g. edges at infinity)
  NC                     number of "edge classes" (H-orbits of edges F0 must hit exactly once)
  cls matrix V x V       class id of edge {x,y} or -1 if the edge may not be used in F0
  C                      number of conditions
  for each condition:  type (0 = union F0 u gF0, perm g given; 1 = union F0 u M, M given)
                       then V ints (perm g) or V ints (M as partner array)
Families:
  cyc N            1-rotational: Z_N on Z_N u {inf}
  grp FILE         1-rotational over the group with multiplication table FILE (left translations)
  even N b         even starter in Z_N (N even), missing elements 0 and b, M = {x, x+N/2} u {inf1 inf2}
"""
import sys

def read_table(fn):
    with open(fn) as f:
        n = int(f.readline())
        T = [list(map(int, f.readline().split())) for _ in range(n)]
    return n, T

def one_rotational(n, T):
    inv = [None] * n
    for i in range(n):
        for j in range(n):
            if T[i][j] == 0:
                inv[i] = j
    V = n + 1; INF = n
    pre = [(0, INF)]
    # class of {x,y} = unordered {x^-1 y, y^-1 x}
    cid = {}
    cls = [[-1] * V for _ in range(V)]
    for x in range(1, n):
        for y in range(1, n):
            if x == y:
                continue
            d1 = T[inv[x]][y]; d2 = T[inv[y]][x]
            key = (min(d1, d2), max(d1, d2))
            if key not in cid:
                cid[key] = len(cid)
            cls[x][y] = cid[key]
    conds = []
    seen = set()
    for d in range(1, n):
        if d in seen:
            continue
        seen.add(d); seen.add(inv[d])
        g = [T[d][x] for x in range(n)] + [INF]
        conds.append((0, g))
    return V, pre, len(cid), cls, conds

def even(N, b):
    assert N % 2 == 0 and b % 2 == 0 and b not in (0, N // 2)
    V = N + 2; I1, I2 = N, N + 1; h = N // 2
    pre = [(0, I1), (b, I2)]
    cls = [[-1] * V for _ in range(V)]
    for x in range(N):
        for y in range(N):
            if x == y or x in (0, b) or y in (0, b):
                continue
            d = (y - x) % N
            d = min(d, N - d)
            if d == h:
                continue
            cls[x][y] = d - 1
    conds = []
    for d in range(1, h + 1):
        g = [(x + d) % N for x in range(N)] + [I1, I2]
        conds.append((0, g))
    M = [(x + h) % N for x in range(N)] + [I2, I1]
    conds.append((1, M))
    return V, pre, h - 1, cls, conds

def dump(V, pre, NC, cls, conds, out):
    w = out.write
    w(f"{V}\n{len(pre)}\n")
    for a, b in pre:
        w(f"{a} {b}\n")
    w(f"{NC}\n")
    for row in cls:
        w(' '.join(map(str, row)) + "\n")
    w(f"{len(conds)}\n")
    for t, g in conds:
        w(f"{t} " + ' '.join(map(str, g)) + "\n")

if __name__ == '__main__':
    k = sys.argv[1]
    if k == 'cyc':
        N = int(sys.argv[2])
        T = [[(a + b) % N for b in range(N)] for a in range(N)]
        dump(*one_rotational(N, T), sys.stdout)
    elif k == 'grp':
        dump(*one_rotational(*read_table(sys.argv[2])), sys.stdout)
    elif k == 'even':
        dump(*even(int(sys.argv[2]), int(sys.argv[3])), sys.stdout)
