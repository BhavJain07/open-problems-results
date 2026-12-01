"""Lottery 2: symmetric hub-gadget configurations on generalised polygons (all vertex orbits evaluated),
plus orbital additions on the near-zero configurations.  Flags any graph with Soltes fraction > 4/5."""
import sys, os, collections, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orbdriver import *

def sides(adj):
    N = len(adj); side = [-1] * N; side[0] = 0; q = [0]
    for x in q:
        for y in adj[x]:
            if side[y] < 0: side[y] = 1 - side[x]; q.append(y)
    return side

def gadget_general(adj, side, cfg):
    """cfg per side s in {0,1}: (F, r, hubK, leaf) ; leaf = pendant vertex on first hub."""
    N = len(adj); off = 0; port = {}; hubs = []; leaves = []
    for v in range(N):
        F, r, hubK, leaf = cfg[side[v]]
        for k, u in enumerate(adj[v]): port[(v, u)] = off + k
        hubs.append([off + len(adj[v]) + t for t in range(r)])
        leaves.append(off + len(adj[v]) + r if (leaf and r) else None)
        off += len(adj[v]) + r + (1 if (leaf and r) else 0)
    E = set()
    def add(a, b):
        if a != b: E.add((min(a, b), max(a, b)))
    for v in range(N):
        F, r, hubK, leaf = cfg[side[v]]
        P = [port[(v, u)] for u in adj[v]]
        for u in adj[v]: add(port[(v, u)], port[(u, v)])
        if F:
            for i in range(len(P)):
                for j in range(i + 1, len(P)): add(P[i], P[j])
        for h in hubs[v]:
            for p in P: add(h, p)
        if hubK:
            for a in range(len(hubs[v])):
                for b in range(a + 1, len(hubs[v])): add(hubs[v][a], hubs[v][b])
        if leaves[v] is not None: add(leaves[v], hubs[v][0])
    return off, sorted(E)

def eval_orbits(n, E):
    gens, orbits, _ = aut_data(n, E)
    orb = collections.defaultdict(list)
    for v, o in enumerate(orbits): orb[o].append(v)
    reps = sorted(((len(vs), vs[0]) for vs in orb.values()), reverse=True)
    W, res = evaluate(n, E, [v for s, v in reps])
    good = sum(s for s, v in reps if res[v] == 0)
    return good, [(s, res[v]) for s, v in reps]

if __name__ == '__main__':
    bases_ = [('PG2(4)', lambda: pg2_incidence(4)), ('PG2(5)', lambda: pg2_incidence(5)), ('W(4)', lambda: gq_symplectic(4)),
              ('W(5)', lambda: gq_symplectic(5)), ('PG2(7)', lambda: pg2_incidence(7)), ('PG2(8)', lambda: pg2_incidence(8)),
              ('PG2(9)', lambda: pg2_incidence(9)), ('W(7)', lambda: gq_symplectic(7))]
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 9000
    for name, fn in bases_:
        adj = fn(); sd = sides(adj); N = len(adj); d = len(adj[0])
        opts = []
        for F in [1, 0]:
            for r in [0, 1, 2, 3]:
                for hubK in ([0, 1] if r >= 2 else [0]):
                    for leaf in ([0, 1] if r >= 1 else [0]):
                        if r == 0 and F == 0: continue
                        opts.append((F, r, hubK, leaf))
        seen = set()
        for c0 in opts:
            for c1 in opts:
                if (c1, c0) in seen: continue
                seen.add((c0, c1))
                mass = (c0[1] + c0[3] + c1[1] + c1[3]) / 2
                if d / (d + mass) <= 0.8: continue
                n, E = gadget_general(adj, sd, (c0, c1))
                if n > maxn: continue
                good, vals = eval_orbits(n, E)
                tag = 'HIT' if 5 * good > 4 * n else ''
                print(name, c0, c1, 'n=%d mass=%.2f' % (n, mass), 'good=%d' % good, vals, tag, flush=True)
