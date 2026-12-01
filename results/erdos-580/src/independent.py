#!/usr/bin/env python3
"""Second, independent encoding of the reduced-host problem (does NOT import
gen.py, uses no symmetry breaking and no leaf-reattachment lemma).

Variables: one per possible host edge (L-L and L-S), numbered by this script.
Constraints: every L-vertex has degree exactly m (naive binomial encoding:
no m+1 incident edges all true, no m incident edges all false), every S-vertex
has degree <= m (trivially true) -- and for the tree T: for every injective map
of T into the 2m host vertices using only possible edges, "not all mapped edges
present" (eager, full tree, no leaf deletion).
Claim checked: UNSAT for every tree on m vertices (so no reduced counterexample
host exists at that m).  Used for m = 3..6 as a cross-check of the main
pipeline.  Also cross-checks trees via networkx (independent enumeration).
"""
import sys, itertools
import networkx as nx
from pysat.solvers import Cadical195

def run(m):
    n = 2 * m
    var = {}
    for a in range(n):
        for b in range(a + 1, n):
            if a < m:  # L-L or L-S; S-S impossible
                var[(a, b)] = var[(b, a)] = len(var) // 2 + 1
    cls = []
    for u in range(m):
        inc = [var[(u, w)] for w in range(n) if w != u]
        for sub in itertools.combinations(inc, m + 1):
            cls.append([-x for x in sub])
        for sub in itertools.combinations(inc, len(inc) - m + 1):
            cls.append(list(sub))
    res = []
    for T in nx.nonisomorphic_trees(m):
        nodes = list(nx.bfs_tree(T, 0))
        par = {v: p for p, v in nx.bfs_edges(T, 0)}
        av = set()
        def rec(i, mp, used):
            if i == m:
                av.add(tuple(sorted(-var[(mp[v], mp[par[v]])] for v in nodes[1:])))
                return
            v = nodes[i]
            for h in range(n):
                if h in used:
                    continue
                if i > 0 and (mp[par[v]], h) not in var:
                    continue
                mp[v] = h
                rec(i + 1, mp, used | {h})
            mp.pop(v, None)
        rec(0, {}, frozenset())
        s = Cadical195(bootstrap_with=cls + [list(c) for c in av])
        r = s.solve()
        s.delete()
        res.append(r)
        print('m=%d tree %s: %d avoidance clauses, %s' % (m, sorted(T.degree(), key=lambda x: x[0]), len(av), 'SAT' if r else 'UNSAT'), flush=True)
    print('m=%d: %d trees, all UNSAT: %s' % (m, len(res), not any(res)))

if __name__ == '__main__':
    for m in map(int, sys.argv[1:]):
        run(m)
