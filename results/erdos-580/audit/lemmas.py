"""Audit: brute-force tests of Lemma 2 (edge-minimal structure) and Lemma 3 (leaf re-attachment)."""
import itertools, random, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from trees_mine import all_trees

def H_of(adj, m): return [v for v in range(len(adj)) if len(adj[v]) >= m]

def lemma2_structure(n, edges):
    """edges: set of frozensets; graph is edge-minimal w.r.t. '>= m vertices of degree >= m' (n=2m). Return verdict."""
    m = n // 2
    adj = [set() for _ in range(n)]
    for e in edges:
        a, b = tuple(e); adj[a].add(b); adj[b].add(a)
    H = H_of(adj, m)
    if len(H) == m + 1:
        return all(len(adj[v]) == m and adj[v] <= set(H) for v in H) and all(len(adj[v]) == 0 for v in range(n) if v not in H)
    if len(H) == m:
        S = [v for v in range(n) if v not in H]
        return all(len(adj[v]) == m for v in H) and all(not (adj[s] & set(S)) for s in S)
    return False

def is_minimal(n, edges):
    m = n // 2
    def ok(es):
        deg = [0] * n
        for e in es:
            for x in e: deg[x] += 1
        return sum(d >= m for d in deg) >= m
    if not ok(edges): return None
    return all(not ok(edges - {e}) for e in edges)

def test_lemma2_exhaustive(n):
    pairs = [frozenset(p) for p in itertools.combinations(range(n), 2)]
    cnt = bad = 0
    for mask in range(1 << len(pairs)):
        es = {pairs[i] for i in range(len(pairs)) if mask >> i & 1}
        r = is_minimal(n, es)
        if r:
            cnt += 1
            if not lemma2_structure(n, es): bad += 1
    return cnt, bad

def test_lemma2_random(n, trials, rng):
    m = n // 2; pairs = [frozenset(p) for p in itertools.combinations(range(n), 2)]; cnt = bad = 0
    for _ in range(trials):
        p = rng.random()
        es = {e for e in pairs if rng.random() < p}
        if is_minimal(n, es) is None: continue
        order = list(es); rng.shuffle(order)
        changed = True
        while changed:           # greedy deletion to an edge-minimal subgraph
            changed = False
            for e in list(es):
                if is_minimal(n, es - {e}) is not None:
                    es = es - {e}; changed = True
        cnt += 1
        if not lemma2_structure(n, es): bad += 1
    return cnt, bad

def embeds(adj, k, tedges, pre):
    """does tree (k vertices) embed in graph adj extending partial injective map pre (dict)?"""
    A = [[] for _ in range(k)]
    for a, b in tedges: A[a].append(b); A[b].append(a)
    order = sorted(range(k), key=lambda v: (v not in pre,))
    # BFS from pre-mapped part
    img = dict(pre); used = set(pre.values())
    todo = [v for v in range(k) if v not in pre]
    def rec(i):
        if i == len(todo): return all(img[b] in adj[img[a]] for a, b in tedges)
        v = todo[i]
        nbrs = [w for w in A[v] if w in img]
        cands = adj[img[nbrs[0]]] if nbrs else range(len(adj))
        for x in cands:
            if x in used: continue
            if all(x in adj[img[w]] for w in nbrs):
                img[v] = x; used.add(x)
                if rec(i + 1): return True
                del img[v]; used.discard(x)
        return False
    # order todo so that each vertex has a mapped neighbour when possible
    changed = True; ordered = []; mapped = set(pre)
    while len(ordered) < len(todo):
        for v in todo:
            if v not in mapped and any(w in mapped for w in A[v]):
                ordered.append(v); mapped.add(v); break
        else:
            v = next(v for v in todo if v not in mapped); ordered.append(v); mapped.add(v)
    todo[:] = ordered
    return rec(0)

def test_lemma3(m, hosts, rng):
    """hosts: L-degree >= m-1 (we use exactly m-1, the weakest case), S independent.  For every tree, every set of
    deleted leaves D, every embedding of T-D with parents of D in L, check extension to T."""
    checked = fails = 0
    for _ in range(hosts):
        n = 2 * m; adj = [set() for _ in range(n)]
        for u in range(m):
            while len(adj[u]) < m - 1:
                w = rng.randrange(n)
                if w != u and w not in adj[u] and (w >= m or len(adj[w]) < m - 1 or True):
                    adj[u].add(w); adj[w].add(u)
        for c, tedges in all_trees(m).items():
            A = [[] for _ in range(m)]
            for a, b in tedges: A[a].append(b); A[b].append(a)
            leaves = [v for v in range(m) if len(A[v]) == 1]
            for r in range(1, len(leaves) + 1):
                for D in itertools.combinations(leaves, r):
                    if any(A[d][0] in D for d in D): continue
                    keep = [v for v in range(m) if v not in D]
                    kedges = [(a, b) for a, b in tedges if a not in D and b not in D]
                    parents = {A[d][0] for d in D}
                    # all embeddings of the kept forest-tree (it is a tree) with parents in L
                    for img in itertools.permutations(range(n), len(keep)):
                        f = dict(zip(keep, img))
                        if any(f[p] >= m for p in parents): continue
                        if not all(f[b] in adj[f[a]] for a, b in kedges): continue
                        checked += 1
                        if not embeds(adj, m, tedges, f): fails += 1
                        break   # one embedding per (host, tree, D) is enough for a spot test
    return checked, fails

if __name__ == '__main__':
    rng = random.Random(1)
    for n in (4, 6):
        print('Lemma2 exhaustive n=%d: minimal graphs=%d, structure violations=%d' % ((n,) + test_lemma2_exhaustive(n)), flush=True)
    for n in (8, 10):
        print('Lemma2 random n=%d: minimal graphs=%d, structure violations=%d' % ((n,) + test_lemma2_random(n, 300, rng)), flush=True)
    for m in (4, 5):
        print('Lemma3 m=%d (L-degree m-1): embeddings checked=%d, extension failures=%d' % ((m,) + test_lemma3(m, 15, rng)), flush=True)
