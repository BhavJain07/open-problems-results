#!/usr/bin/env python3
"""Exhaustive enumeration of simple k-planar drawings by vertex insertion
(independent re-implementation of the Angelini-Bekos-Kaufmann-Schneck scheme).

A drawing is stored as its planarization: a connected plane map given by a clockwise
rotation system.  Nodes are real vertices ('v', label) or crossings ('d', e, f).
Every original edge is a path through <= k crossing nodes.  Drawings are *simple*:
two edges cross at most once and adjacent edges do not cross (WLOG for k <= 3).

insert_vertex(D, v, nbrs) enumerates every way of adding a new vertex v joined to the
existing real vertices nbrs: v is put in some face, then the edges v-u (u in nbrs, in
a fixed order) are routed one at a time.  Since faces of a connected plane map are open
disks, a new curve is determined up to isotopy by: its start corner at v, the
sequence of (at most k) crossed segment-sides, and the end corner at u.  Every
simple k-planar drawing of G+v restricts to one of G, so enumerating all
extensions of all drawings of G (up to isomorphism) gives all drawings of G+v.

Isomorphism: canonical code of the coloured plane map, minimised over all darts and
both orientations (homeomorphisms of the sphere, incl. reflections).  Colours are
'real'/'dummy' (unlabelled) or the vertex label (labelled mode).
"""
import sys, json, itertools, copy


class Drawing:
    def __init__(self):
        self.rot = {}       # node -> list of neighbours, clockwise
        self.kind = {}      # node -> ('v', label) | ('d', eid1, eid2)
        self.edges = []     # eid -> [u, w] (real labels)
        self.seg = {}       # frozenset({a,b}) -> eid
        self.ncross = []    # eid -> number of crossings
        self.crossed = []   # eid -> set of eids it crosses
        self.next_dummy = 0

    def copy(self):
        D = Drawing()
        D.rot = {x: list(l) for x, l in self.rot.items()}
        D.kind = dict(self.kind)
        D.edges = [list(e) for e in self.edges]
        D.seg = dict(self.seg)
        D.ncross = list(self.ncross)
        D.crossed = [set(s) for s in self.crossed]
        D.next_dummy = self.next_dummy
        return D

    # ---------------- basic map operations ----------------
    def succ(self, b, a):
        r = self.rot[b]
        return r[(r.index(a) + 1) % len(r)]

    def faces(self):
        """Faces as lists of darts; the face is to the left of each dart."""
        seen = set(); F = []
        for a in self.rot:
            for b in self.rot[a]:
                if (a, b) in seen:
                    continue
                f = []; x, y = a, b
                while (x, y) not in seen:
                    seen.add((x, y)); f.append((x, y))
                    x, y = y, self.succ(y, x)
                F.append(f)
        return F

    def face_of(self):
        fo = {}
        F = self.faces()
        for i, f in enumerate(F):
            for d in f:
                fo[d] = i
        return F, fo

    def check(self, k):
        V = len(self.rot)
        E = sum(len(l) for l in self.rot.values()) // 2
        F = len(self.faces())
        assert V - E + F == 2, (V, E, F)
        for x, l in self.rot.items():
            assert len(set(l)) == len(l)
            for y in l:
                assert x in self.rot[y]
            if self.kind[x][0] == 'd':
                assert len(l) == 4
                e1, e2 = self.kind[x][1:]
                # opposite segments belong to the same edge, adjacent ones to different edges
                s = [self.seg[frozenset((x, y))] for y in l]
                assert s[0] == s[2] and s[1] == s[3] and s[0] != s[1]
                assert {s[0], s[1]} == {e1, e2}
        for e in range(len(self.edges)):
            assert self.ncross[e] <= k and self.ncross[e] == len(self.crossed[e])

    # ---------------- construction ----------------
    @staticmethod
    def triangle():
        D = Drawing()
        for i in range(3):
            D.kind[i] = ('v', i)
        D.rot = {0: [1, 2], 1: [2, 0], 2: [0, 1]}
        for (a, b) in [(0, 1), (1, 2), (0, 2)]:
            D.seg[frozenset((a, b))] = len(D.edges)
            D.edges.append([a, b]); D.ncross.append(0); D.crossed.append(set())
        return D

    @staticmethod
    def single_edge():
        D = Drawing()
        D.kind = {0: ('v', 0), 1: ('v', 1)}
        D.rot = {0: [1], 1: [0]}
        D.seg[frozenset((0, 1))] = 0
        D.edges = [[0, 1]]; D.ncross = [0]; D.crossed = [set()]
        return D

    def route_new_edge(self, v, u, k, isolated_face=None):
        """Yield every drawing obtained by drawing the new edge v-u (v new or existing).
        The curve is built incrementally: each step goes from the current corner, inside
        the current face, either to a corner of u (finish) or to an interior point of a
        boundary segment that it crosses (creating a crossing node).  Because the partial
        curve is part of the map, faces split by it are handled correctly, and faces of a
        connected plane map are disks, so each step is unique up to isotopy."""
        D0 = self.copy()
        eid = len(D0.edges)
        D0.edges.append([v, u]); D0.ncross.append(0); D0.crossed.append(set())
        if isolated_face is not None:
            D0.kind[v] = ('v', v); D0.rot[v] = []

        def attach(D, cur, node):
            c, r = cur
            if r is None:
                D.rot[c] = [node]
            else:
                rc = D.rot[c]; rc.insert(rc.index(r) + 1, node)

        def rec(D, cur, ncr, used, iso):
            F, fo = D.face_of()
            if iso is not None:
                face = F[iso]
            else:
                c, r = cur
                face = F[fo[(r, c)]]
            c = cur[0]
            # finish at a corner of u
            for (x, y) in face:
                if y == u:
                    E = D.copy()
                    attach(E, cur, u)
                    ru = E.rot[u]; ru.insert(ru.index(x) + 1, c)
                    E.seg[frozenset((c, u))] = eid
                    yield E
            if ncr == k:
                return
            for (a, b) in face:
                g = D.seg[frozenset((a, b))]
                if g == eid or g in used or D.ncross[g] >= k or (set(D.edges[g]) & {u, v}):
                    continue
                E = D.copy()
                d = ('d', E.next_dummy); E.next_dummy += 1
                E.kind[d] = ('d', g, eid)
                E.rot[a][E.rot[a].index(b)] = d
                E.rot[b][E.rot[b].index(a)] = d
                del E.seg[frozenset((a, b))]
                E.seg[frozenset((a, d))] = g; E.seg[frozenset((d, b))] = g
                E.ncross[g] += 1; E.ncross[eid] += 1
                E.crossed[g].add(eid); E.crossed[eid].add(g)
                E.rot[d] = [c, b, a]
                attach(E, cur, d)
                E.seg[frozenset((c, d))] = eid
                yield from rec(E, (d, b), ncr + 1, used | {g}, None)

        if isolated_face is not None:
            yield from rec(D0, (v, None), 0, frozenset(), isolated_face)
        else:
            for r in list(D0.rot[v]):
                yield from rec(D0, (v, r), 0, frozenset(), None)

    def insert_vertex(self, v, nbrs, k):
        """Yield all drawings obtained by adding vertex v adjacent to nbrs (in this order)."""
        assert v not in self.rot
        nf = len(self.faces())

        def rec(D, i):
            if i == len(nbrs):
                yield D; return
            if i == 0:
                for f in range(nf):
                    for E in D.route_new_edge(v, nbrs[0], k, isolated_face=f):
                        yield from rec(E, 1)
            else:
                for E in D.route_new_edge(v, nbrs[i], k):
                    yield from rec(E, i + 1)
        yield from rec(self, 0)

    # ---------------- canonical form ----------------
    def canon(self, labelled=False):
        def colour(x):
            kd = self.kind[x]
            if kd[0] == 'd':
                return -1
            return kd[1] if labelled else 0
        best = None
        for a in self.rot:
            for b in self.rot[a]:
                for dr in (1, -1):
                    num = {a: 0}; ref = {a: b}; order = [a]; code = []
                    qi = 0
                    while qi < len(order):
                        x = order[qi]; qi += 1
                        r = self.rot[x]; L = len(r); j = r.index(ref[x])
                        code.append(colour(x)); code.append(L)
                        for t in range(L):
                            y = r[(j + dr * t) % L]
                            if y not in num:
                                num[y] = len(order); order.append(y); ref[y] = x
                            code.append(num[y])
                        if best is not None and code > best[:len(code)]:
                            break
                    else:
                        if best is None or code < best:
                            best = code
                        continue
        return tuple(best)

    # ---------------- export ----------------
    def to_json(self):
        names = {}
        for x in self.rot:
            kd = self.kind[x]
            names[x] = f"v{kd[1]}" if kd[0] == 'v' else f"c{x[1]}"
        return {
            'edges': self.edges,
            'rotation': {names[x]: [names[y] for y in l] for x, l in self.rot.items()},
            'crossings': {names[x]: [self.kind[x][1], self.kind[x][2]] for x in self.rot if self.kind[x][0] == 'd'},
            'edge_paths': self.edge_paths(names),
        }

    def edge_paths(self, names):
        paths = []
        for eid, (u, w) in enumerate(self.edges):
            p = [u]; prev = None; cur = u
            while cur != w or prev is None:
                nxt = [y for y in self.rot[cur] if self.seg[frozenset((cur, y))] == eid and y != prev]
                if cur != u and self.kind[cur][0] == 'v':
                    break
                assert len(nxt) >= 1
                prev, cur = cur, nxt[0]
                p.append(cur)
                if cur == w:
                    break
            paths.append([names[x] for x in p])
        return paths


def dedupe(drawings, labelled=False):
    out = {}
    for D in drawings:
        c = D.canon(labelled)
        if c not in out:
            out[c] = D
    return list(out.values())


def complete_drawings(nmax, k=2, verbose=True):
    level = [Drawing.triangle()]
    res = {3: level}
    for n in range(4, nmax + 1):
        new = {}
        for D in level:
            for E in D.insert_vertex(n - 1, list(range(n - 1)), k):
                c = E.canon()
                if c not in new:
                    E.check(k); new[c] = E
        level = list(new.values())
        res[n] = level
        if verbose:
            print(f"K{n}: {len(level)} non-isomorphic simple {k}-planar drawings", flush=True)
        if not level:
            break
    return res


if __name__ == '__main__':
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    complete_drawings(nmax)


def triangle_on(a, b, c):
    D = Drawing()
    for x in (a, b, c):
        D.kind[x] = ('v', x)
    D.rot = {a: [b, c], b: [c, a], c: [a, b]}
    for (x, y) in [(a, b), (b, c), (a, c)]:
        D.seg[frozenset((x, y))] = len(D.edges)
        D.edges.append([x, y]); D.ncross.append(0); D.crossed.append(set())
    return D


def greedy_order(n, adj, start):
    order = list(start)
    while len(order) < n:
        rest = [v for v in range(n) if v not in order]
        v = max(rest, key=lambda x: (len(adj[x] & set(order)), len(adj[x])))
        order.append(v)
    return order


def drawings_of(n, edges, k=2, order=None, first_only=False, verbose=False):
    """All simple k-planar drawings (labelled, up to sphere homeomorphism fixing labels)
    of the graph, built by vertex insertion along `order` (first three vertices must
    form a triangle, every later vertex needs a back-neighbour)."""
    adj = {v: set() for v in range(n)}
    for u, v in edges:
        adj[u].add(v); adj[v].add(u)
    if order is None:
        tri = next(((a, b, c) for a, b, c in itertools.combinations(range(n), 3)
                   if b in adj[a] and c in adj[a] and c in adj[b]), None)
        order = greedy_order(n, adj, tri if tri else tuple(edges[0]))
    a, b, c = order[:3]
    if b in adj[a] and c in adj[a] and c in adj[b]:
        level = [triangle_on(a, b, c)]; t0 = 3
    else:
        assert b in adj[a]
        D = Drawing(); D.kind = {a: ('v', a), b: ('v', b)}; D.rot = {a: [b], b: [a]}
        D.seg[frozenset((a, b))] = 0; D.edges = [[a, b]]; D.ncross = [0]; D.crossed = [set()]
        level = [D]; t0 = 2
    for t in range(t0, n):
        v = order[t]
        nb = [u for u in order[:t] if u in adj[v]]
        assert nb, "order must keep the graph connected"
        new = {}
        for D in level:
            for E in D.insert_vertex(v, nb, k):
                if first_only and t == n - 1:
                    E.check(k)
                    return [E], order
                cc = E.canon(labelled=True)
                if cc not in new:
                    E.check(k); new[cc] = E
        level = list(new.values())
        if verbose:
            print(f"  after vertex {t+1}/{n} (v={v}, back-degree {len(nb)}): {len(level)} labelled drawings", flush=True)
        if not level:
            return [], order
    return level, order
