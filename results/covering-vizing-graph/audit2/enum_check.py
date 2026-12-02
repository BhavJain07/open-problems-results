"""Independent enumeration of C_{r,k}(n) (connected, gamma_r >= k), its edge-maximal members and
those with rho_2r < gamma_r, using networkx trees + edge-addition closure + isomorphism tests.
Compares with the authors' list file (rho<gamma edge-maximal graphs) up to isomorphism.
usage: enum_check.py r k n listfile"""
import sys, itertools
import networkx as nx
from prof import load


def dists(Gx):
    return dict(nx.all_pairs_shortest_path_length(Gx))


def gam(Gx, r, D):
    n = Gx.number_of_nodes()
    balls = [sum(1 << v for v in range(n) if D[c][v] <= r) for c in range(n)]
    full = (1 << n) - 1
    for k in range(1, n + 1):
        for C in itertools.combinations(range(n), k):
            s = 0
            for c in C:
                s |= balls[c]
            if s == full:
                return k


def rho(Gx, r, D):
    n = Gx.number_of_nodes(); best = 0
    def rec(cands, sz):
        nonlocal best
        best = max(best, sz)
        if sz + len(cands) <= best:
            return
        for t, v in enumerate(cands):
            rec([u for u in cands[t + 1:] if D[u][v] > 2 * r], sz + 1)
    rec(list(range(n)), 0)
    return best


def main():
    r, k, n, fn = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    buckets = {}
    allg = []
    def add(Gx):
        h = nx.weisfeiler_lehman_graph_hash(Gx, iterations=4)
        for H in buckets.get(h, []):
            if nx.is_isomorphic(Gx, H):
                return False
        buckets.setdefault(h, []).append(Gx); allg.append(Gx); return True
    frontier = []
    for T in nx.nonisomorphic_trees(n):
        if gam(T, r, dists(T)) >= k and add(T):
            frontier.append(T)
    maxl = []
    while frontier:
        nf = []
        for Gx in frontier:
            maximal = True
            for u, v in itertools.combinations(range(n), 2):
                if Gx.has_edge(u, v):
                    continue
                G2 = Gx.copy(); G2.add_edge(u, v)
                if gam(G2, r, dists(G2)) >= k:
                    maximal = False
                    if add(G2):
                        nf.append(G2)
            if maximal:
                maxl.append(Gx)
        frontier = nf
    rl = []
    for Gx in maxl:
        D = dists(Gx)
        g = gam(Gx, r, D)
        if rho(Gx, r, D) < g:
            rl.append(Gx)
    theirs = []
    for (nn, gm, rh, adj) in load(fn):
        if nn != n:
            continue
        H = nx.Graph(); H.add_nodes_from(range(nn))
        for a in range(nn):
            for b in range(a + 1, nn):
                if adj[a] >> b & 1:
                    H.add_edge(a, b)
        theirs.append(H)
    matched = sum(1 for H in theirs if any(nx.is_isomorphic(H, X) for X in rl))
    mine_in = sum(1 for X in rl if any(nx.is_isomorphic(H, X) for H in theirs))
    print(f"r={r} k={k} n={n}: class={len(allg)} maximal={len(maxl)} maximal_rho<gamma={len(rl)} | theirs(n)={len(theirs)} theirs_matched={matched} mine_found_in_theirs={mine_in}", flush=True)


if __name__ == '__main__':
    main()
