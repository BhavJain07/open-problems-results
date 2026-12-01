#!/usr/bin/env python3
"""H-freeness checker, H = complement(P2 u P3) = K_{2,3} plus one edge inside the 3-side.
G contains H (as a subgraph) iff there are vertices a != b whose common
neighbourhood C(a,b) has >= 3 vertices and contains an edge."""
import sys, itertools

def circulant(n, S):
    S = {s % n for s in S}
    assert all((-s) % n in S for s in S) and 0 not in S
    adj = [0]*n
    for u in range(n):
        m = 0
        for s in S: m |= 1 << ((u+s) % n)
        adj[u] = m
    return adj

def L(n, s):
    S, x = set(), 1
    while True:
        S.add(x); x = x*s % n
        if x == 1: break
    return circulant(n, S)

def G_res(n, r):
    S = {pow(a, r, n) for a in range(1, n)} - {0}
    return circulant(n, S)

def find_H(adj, vertex_transitive=False):
    n = len(adj)
    A = range(1) if vertex_transitive else range(n)
    for a in A:
        for b in range(n):
            if b == a: continue
            C = adj[a] & adj[b]
            if bin(C).count('1') < 3: continue
            c = C
            while c:
                low = c & -c; v = low.bit_length()-1; c ^= low
                if adj[v] & C:
                    w = (adj[v] & C).bit_length()-1
                    d = next(x for x in range(n) if (C >> x) & 1 and x not in (v, w))
                    return (a, b, v, w, d)
    return None

def has_K4(adj):
    n = len(adj)
    for u in range(n):
        for v in range(u+1, n):
            if not (adj[u] >> v) & 1: continue
            C = adj[u] & adj[v]
            c = C
            while c:
                low = c & -c; w = low.bit_length()-1; c ^= low
                if adj[w] & C: return True
    return False

if __name__ == '__main__':
    tests = {
      'L(127,5)=G127': (L(127,5), True),
      'L(785,53)': (L(785,53), True),
      'G(941,5)': (G_res(941,5), True),
    }
    extra = [0,1,3,4,6,7,9,10,12,13,15,16,18,19,21,22,24,25,27,28,30,31,33,34,36,37,39,40,42,43,45,46,48,49,51,52,54,55,57,58,60,61,63,66,69,201,204,207,210,213,216,219,222,225,416,419,422,630,642,645]
    g = L(785,53) + [0]
    for x in extra:
        g[x] |= 1 << 785; g[785] |= 1 << x
    tests['G786'] = (g, False)
    for name, (adj, vt) in tests.items():
        deg = bin(adj[0]).count('1')
        print(name, 'n=%d deg0=%d' % (len(adj), deg), 'H-copy:', find_H(adj, vt), flush=True)
