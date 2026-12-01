#!/usr/bin/env python3
"""Independent checker: expand a base factor into the full 1-factorization and test perfection.

usage:
  check.py cyc N  "x,y x,y ..."          starter in Z_N (0 uncovered), vertex inf = N
  check.py grp TABLE "x,y ..."           starter in group with mult table (left translates)
  check.py even N b "x,y ..."            even starter in Z_N, missing 0 and b
  check.py file FACTORS                  explicit list: one factor per line "a-b a-b ..."
Checks: every factor is a perfect matching of V, every edge of K_V lies in exactly one factor,
and the union of every pair of factors is a single cycle through all V vertices.
"""
import sys, itertools

def parse_pairs(s):
    return [tuple(map(int, p.split(','))) for p in s.split()]

def check(factors, V):
    edges = set()
    for F in factors:
        seen = set()
        for a, b in F:
            assert a != b and 0 <= a < V and 0 <= b < V
            assert a not in seen and b not in seen, "not a matching"
            seen.add(a); seen.add(b)
            e = (min(a, b), max(a, b))
            assert e not in edges, f"edge {e} repeated"
            edges.add(e)
        assert len(seen) == V, "not perfect"
    assert len(factors) == V - 1 and len(edges) == V * (V - 1) // 2, "not a 1-factorization"
    mates = []
    for F in factors:
        m = [None] * V
        for a, b in F:
            m[a] = b; m[b] = a
        mates.append(m)
    bad = 0
    for i, j in itertools.combinations(range(len(factors)), 2):
        A, B = mates[i], mates[j]
        # walk alternately from vertex 0
        v, steps, use = 0, 0, 0
        while True:
            v = A[v] if use == 0 else B[v]
            use ^= 1; steps += 1
            if v == 0 and use == 0:
                break
        if steps != V:
            bad += 1
    return bad

def main():
    k = sys.argv[1]
    if k == 'cyc':
        N = int(sys.argv[2]); S = parse_pairs(sys.argv[3]); INF = N
        factors = [[((x + i) % N, (y + i) % N) for x, y in S] + [(i, INF)] for i in range(N)]
        V = N + 1
    elif k == 'grp':
        with open(sys.argv[2]) as f:
            N = int(f.readline()); T = [list(map(int, f.readline().split())) for _ in range(N)]
        S = parse_pairs(sys.argv[3]); INF = N
        factors = [[(T[i][x], T[i][y]) for x, y in S] + [(i, INF)] for i in range(N)]
        V = N + 1
    elif k == 'even':
        N = int(sys.argv[2]); b = int(sys.argv[3]); S = parse_pairs(sys.argv[4])
        I1, I2 = N, N + 1
        factors = [[((x + i) % N, (y + i) % N) for x, y in S] + [(i % N, I1), ((b + i) % N, I2)] for i in range(N)]
        factors.append([(x, x + N // 2) for x in range(N // 2)] + [(I1, I2)])
        V = N + 2
    elif k == 'file':
        factors = []
        with open(sys.argv[2]) as f:
            for line in f:
                if line.strip():
                    factors.append([tuple(map(int, e.split('-'))) for e in line.split()])
        V = len(factors) + 1
    bad = check(factors, V)
    print(f"V={V} factors={len(factors)} pairs={len(factors)*(len(factors)-1)//2} non-Hamiltonian pairs={bad}")
    print("PERFECT" if bad == 0 else "NOT PERFECT")
    sys.exit(0 if bad == 0 else 1)

if __name__ == '__main__':
    main()
