#!/usr/bin/env python3
"""Independent k-planarity decision procedure (audit; written without reading draw_enum.py).

Method: CEGAR over crossing assignments with exact Kuratowski cuts
(after Buchheim-Chimani-Ebner-Gutwenger-Juenger-Klau-Mutzel-Weiskircher 2008).
 * Each edge e=(u,v), u<v, is subdivided into k segments (e,0..k-1), u-side first.
   A drawing with <=k crossings per edge can be subdivided so that every
   segment carries <=1 crossing; crossings can be slid so the crossed segments
   form a prefix (symmetry breaking).
 * Boolean x[s,t] = "segment s crosses segment t".  Given an assignment with
   every segment crossed <=1 times, the planarization is determined uniquely
   (no ordering ambiguity). The assignment is realizable iff that
   planarization is planar (a degree-4 dummy whose rotation is not
   alternating is just a touching point and can be removed).
 * If the planarization contains a Kuratowski subdivision K, let R' be the
   dummies of K at which K uses pieces of BOTH segments, and S(K) the segments
   with a piece in K.  Every realizable assignment satisfies
       OR_{r in R'} not x_r   OR   OR_{s,t in S(K), {s,t} not in R'} x_{s,t}
   (otherwise the subdrawing of S(K) planarized at R' contains a subdivision
   of K).  Images of such clauses under Aut(G) are also valid.
 * mode 'simple': only independent edges cross, each pair at most once
   (WLOG for k<=3 by Pach-Radoicic-Tardos-Toth 2006).  mode 'general': any two
   distinct edges may cross, any number of times (no citation needed).
UNSAT => not k-planar; SAT with planar planarization => k-planar (witness).
"""
import sys, time, json, random, itertools
import planarity
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType

def automorphisms(n, edges, limit=200, seed=1):
    import networkx as nx
    from networkx.algorithms.isomorphism import GraphMatcher
    G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(edges)
    gm = GraphMatcher(G, G)
    auts = []
    for i, a in enumerate(gm.isomorphisms_iter()):
        auts.append(a)
        if len(auts) >= 20000: break
    rnd = random.Random(seed)
    if len(auts) > limit:
        auts = [auts[0]] + rnd.sample(auts[1:], limit - 1)
    return auts

class KPlanar:
    def __init__(self, n, edges, k=2, mode='simple', solver='cadical195',
                 use_aut=True, aut_limit=200, cuts_per_iter=8, euler=True, seed=0):
        self.n, self.k, self.mode = n, k, mode
        self.edges = [tuple(sorted(e)) for e in edges]
        assert len(set(self.edges)) == len(self.edges)
        self.eidx = {e: i for i, e in enumerate(self.edges)}
        m = self.m = len(self.edges)
        self.rnd = random.Random(seed)
        self.cuts_per_iter = cuts_per_iter
        # segments: id = e*k + j
        self.var = {}
        top = 0
        for e in range(m):
            for f in range(e + 1, m):
                a, b = self.edges[e], self.edges[f]
                indep = len(set(a) & set(b)) == 0
                if mode == 'simple' and not indep: continue
                for j in range(k):
                    for l in range(k):
                        top += 1
                        self.var[(e * k + j, f * k + l)] = top
        self.vars_of_seg = {}
        for (s, t), v in self.var.items():
            self.vars_of_seg.setdefault(s, []).append(v)
            self.vars_of_seg.setdefault(t, []).append(v)
        self.top = top
        self.S = Solver(name=solver)
        self.nclauses = 0
        def addcnf(cnf):
            for c in cnf.clauses: self.S.add_clause(c); self.nclauses += 1
            self.top = max(self.top, cnf.nv)
        # <=1 crossing per segment
        for s, vs in self.vars_of_seg.items():
            if len(vs) > 1:
                addcnf(CardEnc.atmost(vs, 1, top_id=self.top, encoding=EncType.seqcounter))
        # symmetry: crossed segments of an edge form a prefix
        for e in range(m):
            for j in range(1, k):
                later = self.vars_of_seg.get(e * k + j, [])
                earlier = self.vars_of_seg.get(e * k + j - 1, [])
                for v in later:
                    self.S.add_clause([-v] + earlier); self.nclauses += 1
        if mode == 'simple':
            for e in range(m):
                for f in range(e + 1, m):
                    vs = [self.var[(e*k+j, f*k+l)] for j in range(k) for l in range(k)
                          if (e*k+j, f*k+l) in self.var]
                    if len(vs) > 1:
                        addcnf(CardEnc.atmost(vs, 1, top_id=self.top, encoding=EncType.seqcounter))
            if euler and n >= 3:
                # simple drawing => planarization is a simple plane graph:
                # m + 2c <= 3(n + c) - 6  =>  c >= m - 3n + 6
                need = m - 3 * n + 6
                if need > 0:
                    addcnf(CardEnc.atleast(list(self.var.values()), need, top_id=self.top,
                                           encoding=EncType.seqcounter))
        self.auts = automorphisms(n, self.edges, limit=aut_limit) if use_aut else [None]
        self.ncuts = 0
        self.iters = 0

    def seg_end(self, s):
        e, j = divmod(s, self.k)
        u, v = self.edges[e]
        k = self.k
        a = u if j == 0 else ('m', e, j - 1)
        b = v if j == k - 1 else ('m', e, j)
        return a, b

    def planarization(self, model_set):
        cross = {}  # seg -> (dummy, other seg)
        for (s, t), v in self.var.items():
            if v in model_set:
                d = ('c', s, t)
                assert s not in cross and t not in cross
                cross[s] = d; cross[t] = d
        pieces = {}  # frozenset(endpoints) -> seg
        for s in range(self.m * self.k):
            a, b = self.seg_end(s)
            if s in cross:
                d = cross[s]
                for p in ((a, d), (d, b)):
                    key = frozenset(p); assert key not in pieces; pieces[key] = s
            else:
                key = frozenset((a, b)); assert key not in pieces; pieces[key] = s
        return pieces

    def cut_from_K(self, Kedges, pieces):
        segsK = set()
        dummy_segs = {}
        for (a, b) in Kedges:
            s = pieces[frozenset((a, b))]
            segsK.add(s)
            for x in (a, b):
                if isinstance(x, tuple) and x[0] == 'c':
                    dummy_segs.setdefault(x, set()).add(s)
        Rp = []
        for d, ss in dummy_segs.items():
            if len(ss) == 2:
                Rp.append((d[1], d[2]))
        return segsK, Rp

    def clause_image(self, segsK, Rp, aut):
        k = self.k
        def mapseg(s):
            if aut is None: return s
            e, j = divmod(s, k)
            u, v = self.edges[e]
            a, b = aut[u], aut[v]
            if a < b: return self.eidx[(a, b)] * k + j
            return self.eidx[(b, a)] * k + (k - 1 - j)
        def key(s, t):
            return (s, t) if s < t else (t, s)
        S2 = sorted(mapseg(s) for s in segsK)
        R2 = set(key(mapseg(s), mapseg(t)) for (s, t) in Rp)
        lits = [-self.var[r] for r in R2]
        for i in range(len(S2)):
            for j in range(i + 1, len(S2)):
                p = (S2[i], S2[j])
                if p in R2: continue
                v = self.var.get(p)
                if v is not None: lits.append(v)
        return lits

    def solve(self, max_iters=10**9, log_every=500, time_limit=None):
        t0 = time.time()
        seen = set()
        while True:
            if not self.S.solve():
                return False, None
            self.iters += 1
            model = set(l for l in self.S.get_model() if l > 0)
            pieces = self.planarization(model)
            pedges = [tuple(p) for p in pieces]
            if planarity.is_planar(pedges):
                cr = [(s, t) for (s, t), v in self.var.items() if v in model]
                return True, cr
            cur = list(pedges)
            for rep in range(self.cuts_per_iter):
                K = planarity.kuratowski_edges(cur)
                if not K: break
                segsK, Rp = self.cut_from_K(K, pieces)
                for aut in self.auts:
                    cl = self.clause_image(segsK, Rp, aut)
                    key = tuple(sorted(cl))
                    if key in seen: continue
                    seen.add(key)
                    self.S.add_clause(cl); self.ncuts += 1
                # remove a random K edge and look for another obstruction
                drop = self.rnd.choice(K)
                dk = frozenset(drop)
                cur = [p for p in cur if frozenset(p) != dk]
                if planarity.is_planar(cur): break
            if log_every and self.iters % log_every == 0:
                print(f"  iter {self.iters} cuts {self.ncuts} t={time.time()-t0:.1f}s", flush=True)
            if self.iters >= max_iters or (time_limit and time.time() - t0 > time_limit):
                return None, None

def decide(n, edges, k=2, **kw):
    t0 = time.time()
    tl = kw.pop('time_limit', None)
    P = KPlanar(n, edges, k=k, **kw)
    res, cr = P.solve(time_limit=tl)
    return dict(result=res, crossings=cr, iters=P.iters, cuts=P.ncuts,
                vars=len(P.var), time_s=round(time.time() - t0, 1))

def complete(n): return list(itertools.combinations(range(n), 2))
def kbip(a, b): return [(i, a + j) for i in range(a) for j in range(b)]

def g6_decode(s):
    s = s.strip()
    data = [ord(c) - 63 for c in s]
    n = data[0]; data = data[1:]
    bits = []
    for d in data:
        for i in range(5, -1, -1): bits.append((d >> i) & 1)
    edges = []; p = 0
    for j in range(1, n):
        for i in range(j):
            if bits[p]: edges.append((i, j))
            p += 1
    return n, edges
