#!/usr/bin/env python3
"""Exact k-planarity test for small graphs by SAT modulo planarity (lazy Kuratowski cuts).

We search over *simple* drawings (independent edges cross at most once, adjacent
edges never cross).  For k <= 3 this is without loss of generality: every k-planar
graph has a simple k-planar drawing (Pach-Radoicic-Tardos-Toth 2006, Lemma 1.1 for
k<=3; see also Hoffmann et al.).  [Soundness of a POSITIVE answer does not depend on
this; it is only used for NEGATIVE answers.]

Variables
  X[e,f]  (e<f independent): e and f cross.
  O[e,f,g] (f<g, both independent of e): along e (from its smaller endpoint) the
           crossing with f comes before the crossing with g (meaningful only if e
           crosses both).
Constraints: sum_f X[e,f] <= k for each e.
For k=2 an edge has at most two crossings and the planarization is fully determined
by X and O.  For k>2 we would need a full order; this script supports k<=2 only.

Loop: SAT solution -> build planarization (dummy vertex per crossing, each edge
becomes a path through its dummies in the chosen order) -> planarity test.
 * planar: a valid 2-planar drawing (touchings, if the embedding realises a dummy
   as a touching rather than a crossing, can be removed and only reduce crossings);
   we output the rotation system of the planarization as a certificate.
 * non-planar: take a Kuratowski subgraph K, let S be the set of original edges having
   a segment in K.  Any assignment agreeing with the current one on {X[e,f]: e,f in S}
   and on O[e,f,g] for e in S whose two crossings are with f,g in S has a planarization
   containing a subdivision of K (delete non-S edges, smooth degree-2 dummies), so we
   add the clause forbidding that partial assignment.
UNSAT => no simple 2-planar drawing => (k<=3 lemma) not 2-planar.
"""
import sys, json, itertools, time
import networkx as nx
import planarity
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool


class KPlanar:
    def __init__(self, n, edges, k=2, extra_clauses_fn=None, verbose=False):
        assert k <= 2
        self.n = n
        self.E = [tuple(sorted(e)) for e in edges]
        assert len(set(self.E)) == len(self.E)
        self.m = len(self.E)
        self.k = k
        self.pool = IDPool()
        self.verbose = verbose
        self.indep = {}
        for i in range(self.m):
            self.indep[i] = [j for j in range(self.m) if j != i and not set(self.E[i]) & set(self.E[j])]
        self.clauses = []
        for i in range(self.m):
            lits = [self.X(i, j) for j in self.indep[i]]
            if len(lits) > k:
                enc = CardEnc.atmost(lits=lits, bound=k, vpool=self.pool, encoding=EncType.seqcounter)
                self.clauses.extend(enc.clauses)
        self.add_subgraph_constraints()

    def pairs_within(self, idxs):
        idxs = sorted(idxs)
        return [(i, j) for a, i in enumerate(idxs) for j in idxs[a+1:]
                if not set(self.E[i]) & set(self.E[j])]

    def add_subgraph_constraints(self):
        # crossing numbers: cr(K5)=cr(K33)=1, cr(K6)=3 ; any drawing of G restricted to
        # such a subgraph is a drawing of it, so it has at least that many crossings.
        eidx = {e: i for i, e in enumerate(self.E)}
        adj = {v: set() for v in range(self.n)}
        for u, v in self.E:
            adj[u].add(v); adj[v].add(u)
        cnt = 0
        for S in itertools.combinations(range(self.n), 5):
            if all(b in adj[a] for a, b in itertools.combinations(S, 2)):
                ids = [eidx[e] for e in itertools.combinations(S, 2)]
                self.clauses.append([self.X(i, j) for i, j in self.pairs_within(ids)]); cnt += 1
        for S in itertools.combinations(range(self.n), 6):
            if all(b in adj[a] for a, b in itertools.combinations(S, 2)):
                ids = [eidx[e] for e in itertools.combinations(S, 2)]
                lits = [self.X(i, j) for i, j in self.pairs_within(ids)]
                enc = CardEnc.atleast(lits=lits, bound=3, vpool=self.pool, encoding=EncType.seqcounter)
                self.clauses.extend(enc.clauses); cnt += 1
        for A in itertools.combinations(range(self.n), 3):
            rest = [v for v in range(self.n) if v not in A and all(v in adj[a] for a in A)]
            for B in itertools.combinations(rest, 3):
                if min(B) < min(A):
                    continue
                ids = [eidx[tuple(sorted((a, b)))] for a in A for b in B]
                self.clauses.append([self.X(i, j) for i, j in self.pairs_within(ids)]); cnt += 1
        self.nsub = cnt

    def X(self, i, j):
        a, b = min(i, j), max(i, j)
        return self.pool.id(('X', a, b))

    def O(self, i, j, l):
        # along edge i, crossing with j before crossing with l ; stored with j<l
        if j < l:
            return self.pool.id(('O', i, j, l))
        return -self.pool.id(('O', i, l, j))

    def decode(self, model):
        val = set(l for l in model if l > 0)
        cross = {i: [] for i in range(self.m)}
        for i in range(self.m):
            for j in self.indep[i]:
                if self.X(i, j) in val:
                    cross[i].append(j)
        order = {}
        for i in range(self.m):
            c = cross[i]
            assert len(c) <= self.k
            if len(c) == 2:
                j, l = sorted(c)
                if self.O(i, j, l) in val:
                    order[i] = [j, l]
                else:
                    order[i] = [l, j]
            else:
                order[i] = list(c)
        return order

    def planarization(self, order, subset=None):
        G = nx.Graph()
        G.add_nodes_from(range(self.n))
        seg_owner = {}
        for i, (u, v) in enumerate(self.E):
            if subset is not None and i not in subset:
                continue
            path = [u] + [('d', min(i, j), max(i, j)) for j in order[i]
                          if subset is None or j in subset] + [v]
            for a, b in zip(path, path[1:]):
                assert not G.has_edge(a, b)
                G.add_edge(a, b)
                seg_owner[frozenset((a, b))] = i
        return G, seg_owner

    def solve(self, time_limit=None, max_iter=10**7):
        s = Cadical153(bootstrap_with=self.clauses)
        it = 0; t0 = time.time()
        while True:
            it += 1
            if not s.solve():
                s.delete()
                return {'result': 'NOT_2PLANAR', 'iterations': it, 'time': time.time() - t0}
            order = self.decode(s.get_model())
            G, owner = self.planarization(order)
            if planarity.is_planar(list(G.edges())):
                planar, cert = nx.check_planarity(G, counterexample=False)
                assert planar
                s.delete()
                rot = {str(v): [str(w) for w in cert.neighbors_cw_order(v)] for v in G.nodes}
                return {'result': '2PLANAR', 'iterations': it, 'time': time.time() - t0,
                        'order': {str(i): order[i] for i in order}, 'rotation': rot}
            S = set(owner[frozenset(e)] for e in planarity.kuratowski_edges(list(G.edges())))
            # greedy minimisation of S
            for i in sorted(S):
                T = S - {i}
                H, _ = self.planarization(order, subset=T)
                if not planarity.is_planar(list(H.edges())):
                    S = T
            clause = []
            Sl = sorted(S)
            for a in range(len(Sl)):
                for b in range(a + 1, len(Sl)):
                    i, j = Sl[a], Sl[b]
                    if set(self.E[i]) & set(self.E[j]):
                        continue
                    if j in order[i]:
                        clause.append(-self.X(i, j))
                    else:
                        clause.append(self.X(i, j))
            for i in Sl:
                if len(order[i]) == 2 and all(j in S for j in order[i]):
                    j, l = order[i]
                    clause.append(-self.O(i, j, l))
            s.add_clause(clause)
            if self.verbose and it % 1000 == 0:
                print(f"  iter {it} t={time.time()-t0:.1f}s |S|={len(S)} |clause|={len(clause)}", flush=True)
            if it >= max_iter or (time_limit and time.time() - t0 > time_limit):
                s.delete()
                return {'result': 'TIMEOUT', 'iterations': it, 'time': time.time() - t0}


def complete_minus(n, removed):
    rem = set(tuple(sorted(e)) for e in removed)
    return [e for e in itertools.combinations(range(n), 2) if e not in rem]


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--graph', help='JSON file {"n":..,"edges":[[u,v],..]}')
    ap.add_argument('--complete', type=int)
    ap.add_argument('--minus', default='[]', help='JSON list of removed edges from K_n')
    ap.add_argument('--out')
    ap.add_argument('--tl', type=float, default=None)
    a = ap.parse_args()
    if a.complete:
        n = a.complete; E = complete_minus(n, json.loads(a.minus))
    else:
        g = json.load(open(a.graph)); n = g['n']; E = [tuple(e) for e in g['edges']]
    kp = KPlanar(n, E, verbose=True)
    r = kp.solve(time_limit=a.tl)
    r['n'] = n; r['edges'] = E
    print(json.dumps({k: r[k] for k in ('result', 'iterations', 'time')}))
    if a.out:
        json.dump(r, open(a.out, 'w'))
