#!/usr/bin/env python3
"""Reference implementation of Wolfe's merge (Pike 2019, Algorithm 1) and a test on Pike's K_56 data.

merge(S1, S2, high, q): S1, S2 starters of Z_q (q = 2m-1, each with one missing element),
high = set of pairs (as frozensets) designated 'high'.  Returns (E, missing) for Z_{2q}.
"""
import sys

def merge(S1, S2, high, q):
    N = 2 * q
    allp = [frozenset(p) for p in S1] + [frozenset(p) for p in S2]
    covered1 = set().union(*[set(p) for p in S1])
    m1 = [x for x in range(q) if x not in covered1]
    assert len(m1) == 1
    m1 = m1[0]
    used = set()
    a = m1 + q
    E = []
    for _ in range(len(allp)):
        x = a % q
        cand = [p for p in allp if x in p and p not in used]
        assert len(cand) == 1, "S1 u S2 is not a Hamilton path from the missing element of S1"
        p = cand[0]
        (y,) = tuple(p - {x})
        dd = (x - y) % q
        d = min(dd, q - dd)
        Y = {y, y + q}
        yh = [z for z in Y if z in ((a - d) % N, (a + d) % N)]
        assert len(yh) == 1
        yh = yh[0]
        b = yh if p not in high else (Y - {yh}).pop()
        E.append((a, b))
        used.add(p)
        a = (Y - {b}).pop()
    covered = set(x for e in E for x in e)
    miss = sorted(set(range(N)) - covered)
    return E, miss

if __name__ == '__main__':
    q = 27
    S1H = [(0,1),(7,11),(12,17),(20,26),(16,25),(8,18),(10,22)]
    S1L = [(2,4),(3,6),(14,21),(15,23),(13,24),(5,19)]
    S2L = [(1,2),(6,10),(16,21),(12,18),(7,25),(5,15),(8,23)]
    S2H = [(24,26),(19,22),(4,11),(9,17),(3,14),(0,13)]
    E, miss = merge(S1H + S1L, S2L + S2H, set(map(frozenset, S1H + S2H)), q)
    pike = [(36,17),(44,12),(39,45),(18,35),(8,50),(23,15),(42,32),(5,46),(19,49),(22,37),(10,6),(33,30),(3,41),(14,21),(48,43),(16,52),(25,34),(7,38),(11,31),(4,2),(29,28),(1,27),(0,40),(13,24),(51,26),(53,20)]
    print("merge output == Pike's even starter:", E == pike, "missing", miss)
