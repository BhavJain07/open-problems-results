"""Independent brute-force checker for switching decks of signed graphs.

A signed graph on vertices 0..n-1 is a dict {frozenset({u,v}): +1/-1}.
Canonical form = lexicographically least tuple of the n*n sign matrix
(0 for non-edges) over all n! relabellings.  No shared code with search.c.

Usage:
  python3 checker.py paper4        # check the 4-vertex example of the paper (Fig. 1)
  python3 checker.py weakpair FILE # same, with weak isomorphism (global sign swap allowed)
  python3 checker.py pair FILE     # FILE: json {"n":..,"G1":[[u,v,s],..],"G2":[[u,v,s],..]}
"""
import itertools, json, sys
from collections import Counter


def matrix(n, G):
    M = [[0] * n for _ in range(n)]
    for e, s in G.items():
        u, v = tuple(e)
        M[u][v] = M[v][u] = s
    return M


def canon(n, G):
    M = matrix(n, G)
    best = None
    for p in itertools.permutations(range(n)):
        t = tuple(M[p[i]][p[j]] for i in range(n) for j in range(n))
        if best is None or t < best:
            best = t
    return best


def switch(G, v):
    return {e: (-s if v in e else s) for e, s in G.items()}


WEAK = False  # if True: isomorphisms may also negate all signs (weak isomorphism)


def canon_w(n, G):
    c = canon(n, G)
    if WEAK:
        c = min(c, canon(n, {e: -s for e, s in G.items()}))
    return c


def deck(n, G):
    return Counter(canon_w(n, switch(G, v)) for v in range(n))


def from_list(L):
    return {frozenset((u, v)): s for u, v, s in L}


def check_pair(n, G1, G2):
    c1, c2 = canon_w(n, G1), canon_w(n, G2)
    d1, d2 = deck(n, G1), deck(n, G2)
    print("isomorphic:", c1 == c2)
    print("same deck:", d1 == d2)
    print("distinct cards in deck:", len(d1))
    return c1 != c2 and d1 == d2


if __name__ == "__main__":
    if sys.argv[1] == "paper4":
        # Fig. 1 of arXiv 2611.13901 (paw graph); vertices relabelled 1..4 -> 0..3.
        left = from_list([(0, 1, +1), (1, 2, -1), (1, 3, +1), (2, 3, -1)])
        # right: positions a,b,c,d carry labels 4,3,2,1; edges a-b -, b-c -, b-d -, c-d +
        right = from_list([(3, 2, -1), (2, 1, -1), (2, 0, -1), (1, 0, +1)])
        ok = check_pair(4, left, right)
        print("paper example is a non-reconstructible pair:", ok)
    elif sys.argv[1] in ("pair", "weakpair"):
        WEAK = sys.argv[1] == "weakpair"
        d = json.load(open(sys.argv[2]))
        ok = check_pair(d["n"], from_list(d["G1"]), from_list(d["G2"]))
        print("VERIFIED non-reconstructible pair:" if ok else "NOT a pair", ok)
