"""Reimplementation of B. S. Ho's Extend (arXiv 2609.12780, Algorithm 1) on N0.
Used as a sanity anchor: prints the permutation prefix and growth statistics.
"""
import sys
from functools import cmp_to_key

def tri(m, n):
    """m <| n in Ho's order: first differing bit k, m_k > n_k."""
    x = m ^ n
    k = (x & -x).bit_length() - 1
    return (m >> k) & 1 == 1

def rev_tri_sorted(S):
    # reverse <|-order: greatest first
    return sorted(S, key=cmp_to_key(lambda a, b: 0 if a == b else (1 if tri(a, b) else -1)))

def extend(P, T):
    m = max(P) if P else 0
    if m == 0:
        S = set(P) | set(T)
        return rev_tri_sorted(S)
    P0 = [x // 2 for x in P if x % 2 == 0]
    P1 = [x // 2 for x in P if x % 2 == 1]
    T0 = {x // 2 for x in T if x % 2 == 0}
    R0 = extend(P0, T0)
    E = [2 * x for x in R0[len(P0):]]
    h = max(E) if E else 0
    T1 = {x // 2 for x in T if x % 2 == 1} | set(range(h))
    R1 = extend(P1, T1)
    O = [2 * x + 1 for x in R1[len(P1):]]
    return P + O + E

if __name__ == '__main__':
    N = int(sys.argv[1])
    P = []
    for n in range(N):
        if n not in P:
            P = extend(P, {n})
        print(n, len(P), max(P).bit_length())
    print(P[:20])
