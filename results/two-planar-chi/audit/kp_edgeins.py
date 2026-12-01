#!/usr/bin/env python3
"""Independent exhaustive k-planarity test (audit), written WITHOUT reading scripts/draw_enum.py.

Method: EDGE-insertion depth-first search over planarizations (rotation systems
with crossing dummies), with memoisation per level by a canonical code of the
labelled map (identifying mirror images).

 * Edges are added one at a time in a fixed order such that the drawn subgraph
   is always connected (vertex order pi with each pi_i adjacent to an earlier
   vertex; the edges of pi_i to earlier vertices follow its introduction).
 * Faces of a connected plane map are open discs, so a new edge is determined up
   to isotopy by: its start corner at u, the ordered sequence of pieces it
   crosses (entering each new face), and its end corner at v (or, if v is new,
   the face in which v is placed).  Every such choice with <= k crossings per
   edge is enumerated, so every k-planar drawing of G restricts, edge by edge,
   to a state that is generated.  Hence "no complete state" => not k-planar.
 * mode 'simple': adjacent edges never cross; two edges cross at most once
   (WLOG for k <= 3, Pach-Radoicic-Tardos-Toth 2006).  mode 'general': only
   self-crossings are excluded (WLOG: they can always be removed).
"""
import sys, time, itertools, hashlib
from array import array

class Map:
    __slots__ = ('nxt', 'prv', 'tail', 'lab', 'ncross', 'nnodes', 'start', 'crossed')
    def copy(self):
        M = Map.__new__(Map)
        M.nxt = self.nxt[:]; M.prv = self.prv[:]; M.tail = self.tail[:]; M.lab = self.lab[:]
        M.ncross = self.ncross[:]; M.nnodes = self.nnodes; M.start = self.start
        M.crossed = self.crossed  # frozenset of crossing label pairs (shared, immutable)
        return M
    def new_pair(self, t1, t2, label):
        d = len(self.nxt)
        self.nxt += [d, d + 1]; self.prv += [d, d + 1]
        self.tail += [t1, t2]; self.lab += [label, label]
        return d
    def insert_after(self, a, p):
        b = self.nxt[a]
        self.nxt[a] = p; self.prv[p] = a; self.nxt[p] = b; self.prv[b] = p
    def replace(self, old, new):
        p = self.prv[old]; q = self.nxt[old]
        if p == old:
            self.nxt[new] = new; self.prv[new] = new
        else:
            self.nxt[p] = new; self.prv[new] = p; self.nxt[new] = q; self.prv[q] = new
        self.nxt[old] = -1; self.prv[old] = -1
    def face(self, d0):
        out = [d0]; nxt = self.nxt; d = nxt[d0 ^ 1]
        while d != d0:
            out.append(d); d = nxt[d ^ 1]
        return out
    def split(self, d):
        """split the piece of dart d (t->h) by a new dummy z; return (z, A1, B):
        A1 = z->t, B = z->h, rotation at z is (B, A1)."""
        t = self.tail[d]; h = self.tail[d ^ 1]; g = self.lab[d]
        z = self.nnodes; self.nnodes += 1
        A = self.new_pair(t, z, g)      # A: t->z, A^1: z->t
        B = self.new_pair(z, h, g)      # B: z->h, B^1: h->z
        self.replace(d, A)
        self.replace(d ^ 1, B ^ 1)
        if self.start == d: self.start = A
        elif self.start == (d ^ 1): self.start = B ^ 1
        self.nxt[B] = A ^ 1; self.prv[B] = A ^ 1; self.nxt[A ^ 1] = B; self.prv[A ^ 1] = B
        return z, A ^ 1, B

class Search:
    def __init__(self, n, edges, k=2, mode='simple', order=None, verbose=True):
        self.n, self.k, self.mode, self.verbose = n, k, mode, verbose
        adj = [set() for _ in range(n)]
        for u, v in edges: adj[u].add(v); adj[v].add(u)
        if order is None:
            # greedy: start at max degree, then most neighbours among chosen
            order = [max(range(n), key=lambda x: len(adj[x]))]
            while len(order) < n:
                rest = [x for x in range(n) if x not in order]
                best = max(rest, key=lambda x: (len(adj[x] & set(order)), len(adj[x])))
                assert adj[best] & set(order), "graph must be connected"
                order.append(best)
        self.order = order
        pos = {v: i for i, v in enumerate(order)}
        E = []
        for i in range(1, n):
            v = order[i]
            nb = sorted((u for u in adj[v] if pos[u] < i), key=lambda u: pos[u])
            for j, u in enumerate(nb):
                E.append((u, v, j == 0))   # (drawn endpoint, other endpoint, v is new)
        assert len(E) == len(edges)
        self.E = E
        self.ends = [frozenset((u, v)) for (u, v, _) in E]
        self.levels = [set() for _ in range(len(E) + 1)]
        self.nodes = 0
        self.found = None
        self.complete_states = []

    def canon(self, M):
        best = None
        for nxt in (M.nxt, M.prv):
            ids = {}; code = array('i')
            s = M.start
            x0 = M.tail[s]
            ids[x0] = 0; queue = [(x0, s)]; qi = 0
            tail = M.tail; lab = M.lab; n = self.n
            while qi < len(queue):
                x, ent = queue[qi]; qi += 1
                code.append(x if x < n else -1)
                d = ent
                rot = []
                while True:
                    h = tail[d ^ 1]
                    if h not in ids:
                        ids[h] = len(ids); queue.append((h, d ^ 1))
                    rot.append(lab[d]); rot.append(ids[h])
                    d = nxt[d]
                    if d == ent: break
                code.append(len(rot)); code.extend(rot)
            c = code.tobytes()
            if best is None or c < best: best = c
        return hashlib.blake2b(best, digest_size=20).digest()

    def can_cross(self, M, eid, g, ncr, crossed_now):
        if g == eid or M.ncross[g] >= self.k or ncr >= self.k: return False
        if self.mode == 'simple':
            if self.ends[g] & self.ends[eid]: return False
            if g in crossed_now: return False
        return True

    def routes(self, M, eid, x, a, v, newv, ncr, crossed_now):
        """yield maps with edge eid completed, routing from corner (a, nxt[a]) at node x."""
        F = M.face(M.nxt[a])
        if newv:
            N = M.copy()
            p = N.new_pair(x, v, eid)
            N.nnodes = max(N.nnodes, 0)
            N.insert_after(a, p)
            N.nxt[p ^ 1] = p ^ 1; N.prv[p ^ 1] = p ^ 1
            yield N
        else:
            for d in F:
                if M.tail[d ^ 1] == v:
                    N = M.copy()
                    p = N.new_pair(x, v, eid)
                    N.insert_after(a, p)
                    N.insert_after(d ^ 1, p ^ 1)
                    yield N
        for d in F:
            g = M.lab[d]
            if not self.can_cross(M, eid, g, ncr, crossed_now): continue
            N = M.copy()
            z, A1, B = N.split(d)
            aa = a
            if a == d: aa = A1 ^ 1          # a was replaced by A (t->z)
            elif a == (d ^ 1): aa = B ^ 1   # a was replaced by B^1 (h->z)
            p = N.new_pair(x, z, eid)
            N.insert_after(aa, p)
            N.insert_after(A1, p ^ 1)
            N.ncross[g] += 1; N.ncross[eid] += 1
            yield from self.routes(N, eid, z, B, v, newv, ncr + 1, crossed_now | {g})

    def add_edge(self, M, i):
        u, v, newv = self.E[i]
        # every corner of u
        firsts = [d for d in range(len(M.nxt)) if M.nxt[d] != -1 and M.tail[d] == u]
        for a in firsts:
            yield from self.routes(M, i, u, a, v, newv, 0, frozenset())

    def canon_unlabelled(self, M):
        """canonical code ignoring vertex/edge labels (for counting drawings up to homeomorphism)."""
        best = None
        live = [d for d in range(len(M.nxt)) if M.nxt[d] != -1 and M.tail[d] < self.n]
        for s in live:
            for nxt in (M.nxt, M.prv):
                ids = {}; code = array('i'); tail = M.tail; n = self.n
                x0 = tail[s]; ids[x0] = 0; queue = [(x0, s)]; qi = 0
                while qi < len(queue):
                    x, ent = queue[qi]; qi += 1
                    code.append(0 if x < n else 1)
                    d = ent; rot = []
                    while True:
                        h = tail[d ^ 1]
                        if h not in ids:
                            ids[h] = len(ids); queue.append((h, d ^ 1))
                        rot.append(ids[h]); d = nxt[d]
                        if d == ent: break
                    code.append(len(rot)); code.extend(rot)
                c = code.tobytes()
                if best is None or c < best: best = c
        return best

    def run(self, time_limit=None, count_all=False):
        t0 = time.time()
        m = len(self.E)
        M = Map(); M.nxt = []; M.prv = []; M.tail = []; M.lab = []
        M.ncross = [0] * m; M.nnodes = self.n; M.crossed = frozenset()
        u, v, _ = self.E[0]
        d = M.new_pair(u, v, 0); M.start = d
        stack = [(M, 1)]
        self.levels[1].add(self.canon(M))
        last = time.time()
        while stack:
            M, i = stack.pop()
            if i == m:
                self.found = M
                if not count_all: return True
                self.complete_states.append(M)
                continue
            for N in self.add_edge(M, i):
                self.nodes += 1
                c = self.canon(N)
                L = self.levels[i + 1]
                if c in L: continue
                L.add(c)
                stack.append((N, i + 1))
            if self.verbose and time.time() - last > 60:
                last = time.time()
                print(f"   t={last-t0:.0f}s nodes={self.nodes} levels={[len(L) for L in self.levels]}", flush=True)
            if time_limit and time.time() - t0 > time_limit:
                return None
        return bool(self.complete_states)

    def verify_found(self):
        """independent sanity check of a found drawing via the planarity package."""
        import planarity
        M = self.found
        pieces = set()
        for d in range(0, len(M.nxt), 2):
            if M.nxt[d] == -1: continue
            pieces.add((M.tail[d], M.tail[d ^ 1]))
        # Euler check of the rotation system (genus 0)
        live = [d for d in range(len(M.nxt)) if M.nxt[d] != -1]
        seen = set(); F = 0
        for d in live:
            if d in seen: continue
            F += 1
            for x in M.face(d): seen.add(x)
        V = len(set(M.tail[d] for d in live)); E = len(live) // 2
        return V - E + F == 2 and planarity.is_planar(list(pieces)), max(M.ncross)

def decide(n, edges, k=2, mode='simple', time_limit=None, verbose=True, order=None):
    t0 = time.time()
    S = Search(n, edges, k=k, mode=mode, order=order, verbose=verbose)
    r = S.run(time_limit=time_limit)
    out = dict(result=r, nodes=S.nodes, states=sum(len(L) for L in S.levels),
               time_s=round(time.time() - t0, 1))
    if r: out['verify'] = S.verify_found()
    if r is False:
        L = max(i for i, Lv in enumerate(S.levels) if Lv)   # deepest level with a drawing
        # the first L+1 edges (in insertion order) already have no k-planar drawing
        out['dead_prefix_edges'] = [(u, v) for (u, v, _) in S.E[:L + 1]]
        out['dead_prefix_m'] = L + 1
        out['dead_prefix_n'] = len(set(x for e in out['dead_prefix_edges'] for x in e))
    out['level_sizes'] = [len(Lv) for Lv in S.levels]
    return out

def complete(n): return list(itertools.combinations(range(n), 2))
def kbip(a, b): return [(i, a + j) for i in range(a) for j in range(b)]
def g6_decode(s):
    s = s.strip(); data = [ord(c) - 63 for c in s]; n = data[0]; data = data[1:]
    bits = []
    for d in data:
        for i in range(5, -1, -1): bits.append((d >> i) & 1)
    edges = []; p = 0
    for j in range(1, n):
        for i in range(j):
            if bits[p]: edges.append((i, j))
            p += 1
    return n, edges
def complement(n, edges):
    S = set(map(frozenset, edges))
    return [e for e in itertools.combinations(range(n), 2) if frozenset(e) not in S]
def join_Ka(a, n, edges):
    """K_a join H, H on vertices a..a+n-1"""
    E = [(i, j) for i in range(a) for j in range(i + 1, a)]
    E += [(i, a + j) for i in range(a) for j in range(n)]
    E += [(a + u, a + v) for u, v in edges]
    return a + n, E
