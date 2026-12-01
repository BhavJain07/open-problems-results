#!/usr/bin/env python3
"""The 3-connected plane graph P on 13 vertices with maximum face size 5 and cyclic chromatic
number 7 (found by run_f5.sh: unique among all 80,495,824 such graphs on 13 vertices; none on
<= 12 vertices).  Builds the face-clique graph G (P plus all face chords), which is 2-planar,
and writes:
  certs/cyclic7_P.json        rotation system and faces of P
  certs/cyclic7_G_drawing.json 2-planar drawing certificate of G (check with check_drawing.py)
  certs/cyclic7_G_colouring.json a proper 7-colouring of G
and verifies chi(G) = 7 with a SAT solver, plus alpha(G), omega(G)."""
import sys, json, math, itertools
import networkx as nx
from pysat.solvers import Cadical153
from pysat.card import CardEnc
base = __file__.rsplit('/', 2)[0]
line = open(base + '/results/f5c3_n13_chi7.txt').read().split('rot:')[1].split()
rot = [list(map(int, x.split(','))) for x in line]
n = len(rot)
P = nx.Graph([(v, u) for v in range(n) for u in rot[v]])
# faces: next(a->b) = (b -> succ_b(a))  (same convention as kcol.c)
seen = set(); faces = []
for v in range(n):
    for u in rot[v]:
        if (v, u) in seen: continue
        f = []; a, b = v, u
        while (a, b) not in seen:
            seen.add((a, b)); f.append(a)
            c = rot[b][(rot[b].index(a) + 1) % len(rot[b])]
            a, b = b, c
        faces.append(f)
E, Fn = P.number_of_edges(), len(faces)
assert n - E + Fn == 2
conn = nx.node_connectivity(P)
print(f"P: n={n} e={E} faces={Fn} sizes={sorted(len(f) for f in faces)} connectivity={conn} degrees={sorted(d for _, d in P.degree())}")
G = nx.Graph(P)
chords = []
for f in faces:
    for x, y in itertools.combinations(f, 2):
        if not P.has_edge(x, y):
            assert not G.has_edge(x, y), "duplicate chord"
            G.add_edge(x, y); chords.append((x, y, tuple(f)))
print(f"G (face-clique graph): n={n} m={G.number_of_edges()}  (5n-10={5*n-10})")
# chromatic number by SAT
def colour_plain(K):
    var = lambda v, c: v * K + c + 1
    s = Cadical153()
    for v in range(n): s.add_clause([var(v, c) for c in range(K)])
    for u, w in G.edges():
        for c in range(K): s.add_clause([-var(u, c), -var(w, c)])
    ok = s.solve()
    col = None
    if ok:
        m = set(x for x in s.get_model() if x > 0)
        col = {v: next(c for c in range(K) if var(v, c) in m) for v in range(n)}
    return ok, col
ok6, _ = colour_plain(6); ok7, col7 = colour_plain(7)
assert not ok6 and ok7
assert all(col7[u] != col7[w] for u, w in G.edges())
omega = max(len(c) for c in nx.find_cliques(G))
alpha = max(len(c) for c in nx.find_cliques(nx.complement(G)))
print(f"chi(G)=7 (6-colouring UNSAT, 7-colouring found); omega(G)={omega}; alpha(G)={alpha}")
# 2-planar drawing: draw each face's chords inside the face as in a convex polygon.
# Face traced as above has the face on the right (boundary clockwise if rotations are ccw),
# so place face vertex b_k at angle -2*pi*k/L.
cross_id = 0; rotation = {}; paths = {}
corner_insert = {}   # (vertex, prev, next) -> list of (angle, first node)
local = {}           # crossing node -> list of (angle, nbr)
def key(e): return tuple(sorted(e))
for f in faces:
    L = len(f)
    if L <= 3: continue
    pos = {f[k]: (math.cos(-2 * math.pi * k / L), math.sin(-2 * math.pi * k / L)) for k in range(L)}
    ch = [(f[i], f[j]) for i, j in itertools.combinations(range(L), 2) if not P.has_edge(f[i], f[j])]
    def inter(p1, p2, p3, p4):
        d = (p2[0]-p1[0])*(p4[1]-p3[1]) - (p2[1]-p1[1])*(p4[0]-p3[0])
        if abs(d) < 1e-12: return None
        t = ((p3[0]-p1[0])*(p4[1]-p3[1]) - (p3[1]-p1[1])*(p4[0]-p3[0])) / d
        s = ((p3[0]-p1[0])*(p2[1]-p1[1]) - (p3[1]-p1[1])*(p2[0]-p1[0])) / d
        if 1e-9 < t < 1 - 1e-9 and 1e-9 < s < 1 - 1e-9:
            return t, (p1[0] + t*(p2[0]-p1[0]), p1[1] + t*(p2[1]-p1[1]))
        return None
    X = {}
    for c1, c2 in itertools.combinations(ch, 2):
        if set(c1) & set(c2): continue
        r = inter(pos[c1[0]], pos[c1[1]], pos[c2[0]], pos[c2[1]])
        if r:
            X[(c1, c2)] = (f'c{cross_id}', r[1]); cross_id += 1
    allpos = dict((f'v{v}', p) for v, p in pos.items())
    for (c1, c2), (name, p) in X.items(): allpos[name] = p
    for c in ch:
        pts = []
        for (c1, c2), (name, p) in X.items():
            if c in (c1, c2):
                a = pos[c[0]]; t = math.hypot(p[0]-a[0], p[1]-a[1]); pts.append((t, name))
        path = [f'v{c[0]}'] + [nm for _, nm in sorted(pts)] + [f'v{c[1]}']
        paths[key(c)] = path if c[0] < c[1] else path[::-1]
        for x, y in zip(path, path[1:]):
            for s_, t_ in ((x, y), (y, x)):
                ang = math.atan2(allpos[t_][1]-allpos[s_][1], allpos[t_][0]-allpos[s_][0])
                if s_.startswith('c'): local.setdefault(s_, []).append((ang, t_))
                else:
                    v = int(s_[1:]); k = f.index(v)
                    corner_insert.setdefault((v, f[k-1], f[(k+1) % L]), []).append((ang, t_, pos))
for x, l in local.items():
    rotation[x] = [t for _, t in sorted(l)]     # ccw order
for v in range(n):
    r = []
    for i, u in enumerate(rot[v]):
        r.append(f'v{u}')
        nxt = rot[v][(i + 1) % len(rot[v])]
        # corner between u and nxt (ccw) at v: the face whose trace goes u -> v -> nxt
        ins = corner_insert.get((v, u, nxt), [])
        if ins:
            pos = ins[0][2]; pv = pos[v]; pu = pos[u]
            a0 = math.atan2(pu[1]-pv[1], pu[0]-pv[0])
            ins = sorted(ins, key=lambda z: (z[0] - a0) % (2 * math.pi))
            r += [t for _, t, _ in ins]
    rotation[f'v{v}'] = r
for u, w in P.edges(): paths[key((u, w))] = [f'v{min(u,w)}', f'v{max(u,w)}']
edges = sorted(key(e) for e in G.edges())
cert = {'edges': [list(e) for e in edges], 'rotation': rotation, 'edge_paths': [paths[e] for e in edges],
        'description': '2-planar drawing of the face-clique graph of the 13-vertex 3-connected plane graph with max face 5 and cyclic chromatic number 7'}
json.dump(cert, open(base + '/certs/cyclic7_G_drawing.json', 'w'), indent=0)
json.dump({'n': n, 'rotation': rot, 'faces': faces, 'connectivity': conn}, open(base + '/certs/cyclic7_P.json', 'w'), indent=1)
json.dump({'colouring': col7, 'K': 7, 'edges': [list(e) for e in edges]}, open(base + '/certs/cyclic7_G_colouring.json', 'w'), indent=1)
print('faces:', faces)
print('crossings:', cross_id)
