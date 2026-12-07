#!/usr/bin/env python3
"""Independent girth check: expand a J x L exponent matrix with circulant
size p into the full (J p) x (L p) parity-check matrix, build the Tanner
graph, and compute its girth by BFS from every vertex (exact, shortest
cycle through each start vertex).  No use of Fossorier's condition.

Usage: verify_girth.py p  "r0c0 r0c1 ...; r1c0 ...; ..."
   or: verify_girth.py FILE   (blocks: line 'p=<p>' then J rows of ints)
"""
import sys
from collections import deque


def tanner(E, p):
    J, L = len(E), len(E[0])
    n_chk = J * p
    adj = [[] for _ in range(n_chk + L * p)]
    for i in range(J):
        for j in range(L):
            s = E[i][j] % p
            for r in range(p):
                c = n_chk + j * p + (r + s) % p   # row r of CPM I^s has its 1 at column r+s
                adj[i * p + r].append(c)
                adj[c].append(i * p + r)
    return adj


def girth(adj):
    best = 10 ** 9
    n = len(adj)
    for s in range(n):
        dist = [-1] * n
        par = [-1] * n
        dist[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            if 2 * dist[u] + 1 >= best:
                break
            for v in adj[u]:
                if dist[v] < 0:
                    dist[v] = dist[u] + 1
                    par[v] = u
                    q.append(v)
                elif v != par[u]:
                    best = min(best, dist[u] + dist[v] + 1)
    return best


def check(E, p):
    J, L = len(E), len(E[0])
    assert all(len(r) == L for r in E)
    adj = tanner(E, p)
    # sanity: regular degrees
    assert all(len(adj[v]) == L for v in range(J * p))
    assert all(len(adj[v]) == J for v in range(J * p, J * p + L * p))
    return girth(adj)


def main():
    a = sys.argv[1:]
    if len(a) == 2:
        p = int(a[0])
        E = [[int(t) for t in row.split()] for row in a[1].split(';') if row.strip()]
        print(f"p={p} J={len(E)} L={len(E[0])} girth={check(E, p)}")
        return
    blocks, cur, p = [], [], None
    for line in open(a[0]):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('p='):
            if cur:
                blocks.append((p, cur))
            p, cur = int(line[2:].split()[0]), []
        else:
            cur.append([int(t) for t in line.split()])
    if cur:
        blocks.append((p, cur))
    for p, E in blocks:
        print(f"p={p} J={len(E)} L={len(E[0])} girth={check(E, p)}")


if __name__ == '__main__':
    main()
