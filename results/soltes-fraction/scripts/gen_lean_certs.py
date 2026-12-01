"""Emit Lean literal distance matrices for G and each G - v (independent pure-Python BFS)."""
import sys
def bfs(n, adj, s, skip):
    d = [0] * n; seen = [False] * n; seen[s] = True; q = [s]
    if skip is not None: seen[skip] = True
    for x in q:
        for y in adj[x]:
            if not seen[y]: seen[y] = True; d[y] = d[x] + 1; q.append(y)
    return d
def mats(n, edges):
    adj = [[] for _ in range(n)]
    for a, b in edges: adj[a].append(b); adj[b].append(a)
    base = [bfs(n, adj, s, None) for s in range(n)]
    dels = [[(bfs(n, adj, s, v) if s != v else [0]*n) for s in range(n)] for v in range(n)]
    return base, dels
def lean_mat(M):
    return "[" + ",\n    ".join("[" + ",".join(map(str, row)) + "]" for row in M) + "]"
if __name__ == '__main__':
    n = 11; E = [(i, (i + 1) % 11) for i in range(11)]
    base, dels = mats(n, E)
    print("def c11Base : List (List ℕ) :=\n  " + lean_mat(base))
    print("def c11Del : List (List (List ℕ)) :=\n  [" + ",\n  ".join(lean_mat(M) for M in dels) + "]")
