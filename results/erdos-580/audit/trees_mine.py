"""Audit: own tree enumeration (leaf-growth + centre-rooted AHU canonical form).
Usage: python trees_mine.py K [runs/treesK.txt]  -> counts, and checks bijection with the given list."""
import sys
from functools import lru_cache

def adj_of(n, edges):
    A = [[] for _ in range(n)]
    for u, v in edges:
        A[u].append(v); A[v].append(u)
    return A

def centres(A):
    n = len(A); deg = [len(a) for a in A]; leaves = [v for v in range(n) if deg[v] <= 1]
    rem = n; removed = [False]*n
    while rem > 2:
        nl = []
        for v in leaves:
            removed[v] = True; rem -= 1
            for w in A[v]:
                if not removed[w]:
                    deg[w] -= 1
                    if deg[w] == 1: nl.append(w)
        leaves = nl
    return [v for v in range(n) if not removed[v]]

def canon(A):
    def enc(v, p):
        return "(" + "".join(sorted(enc(w, v) for w in A[v] if w != p)) + ")"
    return min(enc(c, -1) for c in centres(A))

def is_tree(n, edges):
    if len(edges) != n - 1: return False
    A = adj_of(n, edges); seen = {0}; st = [0]
    while st:
        v = st.pop()
        for w in A[v]:
            if w not in seen: seen.add(w); st.append(w)
    return len(seen) == n

def all_trees(K):
    cur = {canon(adj_of(1, [])): []}
    for n in range(1, K):
        nxt = {}
        for c, edges in cur.items():
            for v in range(n):
                e2 = edges + [(v, n)]
                k = canon(adj_of(n + 1, e2))
                if k not in nxt: nxt[k] = e2
        cur = nxt
    return cur

if __name__ == "__main__":
    K = int(sys.argv[1]); mine = all_trees(K)
    print("k=%d mine=%d" % (K, len(mine)))
    if len(sys.argv) > 2:
        theirs = {}
        bad = 0
        for line in open(sys.argv[2]):
            p = line.split(); idx = int(p[0])
            edges = [tuple(map(int, e.split('-'))) for e in p[1:]]
            vs = {x for e in edges for x in e}
            if K == 1: vs = {0}
            if vs != set(range(K)) or not is_tree(K, edges): print("NOT A TREE", idx); bad += 1; continue
            c = canon(adj_of(K, edges))
            if c in theirs: print("DUPLICATE", idx, theirs[c]); bad += 1
            theirs[c] = idx
        print("theirs=%d distinct=%d missing=%d extra=%d bad=%d" % (
            sum(1 for _ in open(sys.argv[2])), len(theirs), len(set(mine) - set(theirs)), len(set(theirs) - set(mine)), bad))
        # identify paths/stars
        n = K
        pathc = canon(adj_of(n, [(i, i+1) for i in range(n-1)]))
        print("path index in list:", theirs.get(pathc))
