"""Independent verifier: pure Python, no pruning, exact Fractions, definitions of KSV18.
Reads graph6 strings (last whitespace token of each line) on stdin. For each graph prints
n, m, mindeg, tau(G) (None = complete) and whether tau(G-e) < tau(G) for every edge e
(tau of a disconnected graph = 0)."""
import sys
from fractions import Fraction
from itertools import combinations

def parse_g6(s):
    data = [ord(c) - 63 for c in s]
    n = data[0]; bits = []
    for x in data[1:]:
        bits.extend((x >> (5 - i)) & 1 for i in range(6))
    E = set(); k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]: E.add((i, j))
            k += 1
    return n, E

def ncomp(n, E, removed):
    parent = {v: v for v in range(n) if v not in removed}
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for (u, v) in E:
        if u in parent and v in parent:
            ru, rv = find(u), find(v)
            if ru != rv: parent[ru] = rv
    return sum(1 for v in parent if find(v) == v)

def toughness(n, E):
    if ncomp(n, E, set()) != 1: return Fraction(0)
    best = None
    for s in range(0, n + 1):
        for S in combinations(range(n), s):
            c = ncomp(n, E, set(S))
            if c >= 2:
                r = Fraction(s, c)
                if best is None or r < best: best = r
    return best

def main():
    for line in sys.stdin:
        tok = line.split()
        if not tok or tok[-1].startswith('>'): continue
        n, E = parse_g6(tok[-1])
        deg = [0] * n
        for u, v in E: deg[u] += 1; deg[v] += 1
        t = toughness(n, E)
        if t is None:
            print(tok[-1], 'complete'); continue
        minimal = all((lambda te: te is not None and te < t)(toughness(n, E - {e})) for e in E)
        print(f"{tok[-1]} n={n} m={len(E)} mindeg={min(deg)} tau={t} minimally_tough={minimal}")

if __name__ == '__main__':
    main()
