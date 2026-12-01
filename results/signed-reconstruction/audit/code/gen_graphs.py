# Auditor's independent enumeration of all simple graphs on n vertices up to isomorphism,
# by edge-addition closure deduplicated with nauty canonical certificates (pynauty).
# Output: one line per graph: "<grpsize> <m> u1 v1 u2 v2 ..."
import sys, itertools, pynauty
n = int(sys.argv[1])
pairs = list(itertools.combinations(range(n), 2))
def cert(edges):
    adj = {i: [] for i in range(n)}
    for (u, v) in edges:
        adj[u].append(v); adj[v].append(u)
    g = pynauty.Graph(n, directed=False, adjacency_dict=adj)
    return pynauty.certificate(g), g
seen = {}
level = [frozenset()]
c0, g0 = cert([])
seen[c0] = frozenset()
allg = [frozenset()]
while level:
    nxt = []
    for E in level:
        for p in pairs:
            if p in E: continue
            F = E | {p}
            c, _ = cert(F)
            if c not in seen:
                seen[c] = F; nxt.append(F); allg.append(F)
    level = nxt
out = sys.stdout
for E in allg:
    adj = {i: [] for i in range(n)}
    for (u, v) in E:
        adj[u].append(v); adj[v].append(u)
    g = pynauty.Graph(n, directed=False, adjacency_dict=adj)
    gens, grpsize1, grpsize2, orbits, numorb = pynauty.autgrp(g)
    gs = round(grpsize1 * 10**grpsize2)
    out.write("%d %d %s\n" % (gs, len(E), " ".join("%d %d" % e for e in sorted(E))))
sys.stderr.write("n=%d graphs=%d\n" % (n, len(allg)))
