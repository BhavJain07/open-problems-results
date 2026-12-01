"""Produce an explicit certificate for a pair with equal switching decks:
a bijection pi of vertices and, for each v, an isomorphism phi_v (and in weak mode a
global sign flag eps_v) from G1 switched at v to G2 switched at pi(v).
Usage: python3 certify.py FILE [weak]  -> prints JSON certificate."""
import itertools, json, sys
d = json.load(open(sys.argv[1])); weak = len(sys.argv) > 2
n = d["n"]
def mat(L):
    M = [[0]*n for _ in range(n)]
    for u, v, s in L: M[u][v] = M[v][u] = s
    return M
def sw(M, x):
    return [[(-M[u][v] if ((u == x) != (v == x)) else M[u][v]) for v in range(n)] for u in range(n)]
G1, G2 = mat(d["G1"]), mat(d["G2"])
def find_iso(A, B):
    for eps in ([1, -1] if weak else [1]):
        for p in itertools.permutations(range(n)):
            if all(A[u][v] == eps*B[p[u]][p[v]] for u in range(n) for v in range(n)):
                return list(p), eps
    return None
cards1 = [sw(G1, v) for v in range(n)]; cards2 = [sw(G2, w) for w in range(n)]
used = [False]*n; pi = [None]*n; phis = [None]*n; epss = [None]*n
# bipartite matching by simple backtracking over iso relation
iso = {(v, w): find_iso(cards1[v], cards2[w]) for v in range(n) for w in range(n)}
def bt(v):
    if v == n: return True
    for w in range(n):
        if not used[w] and iso[(v, w)]:
            used[w] = True; pi[v] = w
            if bt(v+1): return True
            used[w] = False
    return False
assert bt(0)
for v in range(n):
    phis[v], epss[v] = iso[(v, pi[v])]
print(json.dumps({"n": n, "G1": G1, "G2": G2, "pi": pi, "phi": phis, "eps": epss}))
