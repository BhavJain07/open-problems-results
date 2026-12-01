"""Audit: independent CEGAR encodings (does not import anything from src/).
Mode 'orig'  : ORIGINAL statement on n vertices (no Lemma 2, no Lemma 3, no symmetry breaking):
               edge var for every pair; selector h_v -> deg(v) >= ceil(n/2); sum h >= ceil(n/2).
               Tree size k <= floor(n/2).  (threshold parameters can be lowered for discrimination tests)
Mode 'red'   : reduced host of Lemma 2 (|L|=|S|=m, L-degree exactly m, S independent), no symmetry
               breaking, no leaf lemma; full-tree embeddings only.
Embeddings found by own backtracking.  SAT via pysat (Glucose4 / CaDiCaL153) with pysat CardEnc.
"""
import sys, itertools, random
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from trees_mine import all_trees

def tree_order(k, edges):
    A = [[] for _ in range(k)]
    for u, v in edges: A[u].append(v); A[v].append(u)
    order = [0]; par = {0: -1}
    for v in order:
        for w in A[v]:
            if w not in par: par[w] = v; order.append(w)
    return order, par

def embeddings(adj, nv, k, edges, limit):
    """yield frozensets of host edges = images of tree edges, distinct, up to limit"""
    order, par = tree_order(k, edges)
    img = {}; used = set(); out = set()
    def rec(i):
        if len(out) >= limit: return
        if i == k:
            out.add(frozenset(tuple(sorted((img[v], img[par[v]]))) for v in order[1:])); return
        v = order[i]
        cands = range(nv) if par[v] < 0 else adj[img[par[v]]]
        for x in cands:
            if x in used: continue
            img[v] = x; used.add(x); rec(i + 1); used.discard(x)
    rec(0)
    return out

def run(mode, n, k, edges, deg_thr=None, cnt_thr=None, K=50, seed=1):
    pool = IDPool()
    if mode == 'orig':
        nv = n
        E = {(u, v): pool.id(('e', u, v)) for u, v in itertools.combinations(range(n), 2)}
        dt = deg_thr if deg_thr is not None else (n + 1) // 2
        ct = cnt_thr if cnt_thr is not None else (n + 1) // 2
        cls = []
        H = [pool.id(('h', v)) for v in range(n)]
        for v in range(n):
            inc = [E[tuple(sorted((v, w)))] for w in range(n) if w != v]
            c = CardEnc.atleast(inc, bound=dt, vpool=pool, encoding=EncType.seqcounter)
            for cl in c.clauses: cls.append(cl + [-H[v]])   # h_v -> (deg >= dt)  (aux vars local)
        cls += CardEnc.atleast(H, bound=ct, vpool=pool, encoding=EncType.seqcounter).clauses
    else:
        m = n // 2; nv = 2 * m
        E = {}
        for u in range(m):
            for w in range(u + 1, 2 * m): E[(u, w)] = pool.id(('e', u, w))
        cls = []
        d = deg_thr if deg_thr is not None else m
        for u in range(m):
            inc = [E[tuple(sorted((u, w)))] for w in range(2 * m) if w != u]
            cls += CardEnc.equals(inc, bound=d, vpool=pool, encoding=EncType.seqcounter).clauses
    s = Solver(name='cd15', bootstrap_with=cls)
    rounds = 0; added = 0
    while True:
        if not s.solve():
            s.delete(); return ('UNSAT', rounds, added, None)
        mod = set(l for l in s.get_model() if l > 0)
        adj = [[] for _ in range(nv)]
        for (u, w), x in E.items():
            if x in mod: adj[u].append(w); adj[w].append(u)
        for a in adj: random.Random(seed + rounds).shuffle(a)
        embs = embeddings(adj, nv, k, edges, K)
        if not embs:
            s.delete(); return ('SAT', rounds, added, adj)
        for es in embs:
            s.add_clause([-E[e] for e in es]); added += 1
        rounds += 1

if __name__ == '__main__':
    mode = sys.argv[1]; lo, hi = int(sys.argv[2]), int(sys.argv[3])
    for n in range(lo, hi + 1):
        kmax = n // 2
        ks = [kmax] if mode == 'red' else range(1, kmax + 1)
        res = []
        for k in ks:
            for c, edges in all_trees(k).items():
                r = run(mode, n, k, edges)
                res.append(r[0])
                if r[0] != 'UNSAT': print('  COUNTEREXAMPLE?', n, k, edges, r)
        print(mode, 'n=%d' % n, 'trees=%d' % len(res), 'UNSAT=%d' % res.count('UNSAT'), flush=True)
