"""Independent pure-Python cross-check (no C code) of selected reported values."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bases import pg2_incidence, decorated

def wiener(n, adj, skip=None):
    tot = 0
    for s in range(n):
        if s == skip: continue
        d = {s: 0}; q = [s]
        for x in q:
            for y in adj[x]:
                if y != skip and y not in d: d[y] = d[x] + 1; q.append(y)
        if len(d) != n - (skip is not None): return None
        tot += sum(d.values())
    return tot // 2

def adjlist(n, E):
    adj = [[] for _ in range(n)]
    for a, b in E: adj[a].append(b); adj[b].append(a)
    return adj

# C_11
n = 11; A = adjlist(n, [(i, (i + 1) % n) for i in range(n)])
W = wiener(n, A); print('C11 W =', W, 'soltes =', sum(wiener(n, A, v) == W for v in range(n)))
# PG(2,4) hub gadget (F = K5, one hub): Delta(port), Delta(hub)
adjH = pg2_incidence(4); n, E, port, hubs = decorated(adjH, 1, 1); A = adjlist(n, E)
W = wiener(n, A); p = port[(0, adjH[0][0])]; h = hubs[0][0]
print('PG(2,4) gadget n =', n, 'W =', W, 'Delta(port) =', W - wiener(n, A, p), 'Delta(hub) =', W - wiener(n, A, h))
