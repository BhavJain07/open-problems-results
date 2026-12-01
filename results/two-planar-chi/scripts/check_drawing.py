#!/usr/bin/env python3
"""Independent checker for a k-planar drawing certificate (does not import draw_enum).

Certificate JSON:
  "edges":      [[u,w],...]             original graph, vertices are integers
  "rotation":   {node: [nbrs clockwise]} planarization; real vertices "v<i>", crossings "c<j>"
  "edge_paths": [[node,...],...]         for each original edge, its path in the planarization
Checks:
  1. rotation system is symmetric, simple, connected, and has genus 0 (V - E + F = 2),
     so it is a plane map (a drawing on the sphere);
  2. every crossing node has degree 4 and the two edge paths through it use
     opposite positions in its rotation (a genuine crossing, not a touching);
  3. every planarization edge lies on exactly one edge path; each path runs from "v<u>"
     to "v<w>" through crossing nodes only;
  4. every original edge has <= k crossings; no edge crosses itself; independent edges
     cross at most once; adjacent edges never cross (simple drawing);
  5. the set of original edges equals the given graph (simple).
Usage: check_drawing.py cert.json [k]
"""
import sys, json


def check(cert, k=2):
    rot = cert['rotation']; E = [tuple(e) for e in cert['edges']]; P = cert['edge_paths']
    assert len(set(tuple(sorted(e)) for e in E)) == len(E), "multi-edge"
    assert all(u != w for u, w in E)
    for x, l in rot.items():
        assert len(set(l)) == len(l), f"repeated neighbour at {x}"
        for y in l:
            assert x in rot[y], f"asymmetric {x}-{y}"
    V = len(rot); M = sum(len(l) for l in rot.values()) // 2
    # connected
    seen = {next(iter(rot))}; st = list(seen)
    while st:
        x = st.pop()
        for y in rot[x]:
            if y not in seen:
                seen.add(y); st.append(y)
    assert len(seen) == V, "planarization not connected"
    # faces
    dseen = set(); F = 0
    for a in rot:
        for b in rot[a]:
            if (a, b) in dseen:
                continue
            F += 1; x, y = a, b
            while (x, y) not in dseen:
                dseen.add((x, y))
                r = rot[y]; z = r[(r.index(x) + 1) % len(r)]
                x, y = y, z
    assert V - M + F == 2, f"not planar map: V={V} E={M} F={F}"
    # paths
    owner = {}
    through = {}
    assert len(P) == len(E)
    for i, ((u, w), p) in enumerate(zip(E, P)):
        assert p[0] == f"v{u}" and p[-1] == f"v{w}", f"path {i} endpoints"
        for x in p[1:-1]:
            assert x.startswith('c'), f"path {i} passes through a vertex"
        assert len(p) - 2 <= k, f"edge {i} has {len(p)-2} crossings"
        assert len(set(p)) == len(p), f"edge {i} self-intersects"
        for a, b in zip(p, p[1:]):
            assert b in rot[a], f"path {i} uses non-edge {a}-{b}"
            key = frozenset((a, b))
            assert key not in owner, "segment on two paths"
            owner[key] = i
        for j in range(1, len(p) - 1):
            through.setdefault(p[j], []).append((i, p[j - 1], p[j + 1]))
    assert len(owner) == M, "planarization has edges not on any path"
    crossings = {}
    for x, l in rot.items():
        if x.startswith('c'):
            assert len(l) == 4, f"crossing {x} degree {len(l)}"
            t = through.get(x, [])
            assert len(t) == 2, f"crossing {x} not on exactly two paths"
            (i, a1, b1), (j, a2, b2) = t
            assert i != j
            pa, pb = l.index(a1), l.index(b1)
            assert (pa - pb) % 4 == 2, f"{x}: edge {i} does not pass straight (touching)"
            assert not set(E[i]) & set(E[j]), f"adjacent edges {E[i]},{E[j]} cross"
            key = frozenset((i, j))
            assert key not in crossings, f"edges {E[i]},{E[j]} cross twice"
            crossings[key] = x
        else:
            assert x.startswith('v')
    return {'vertices': len([x for x in rot if x.startswith('v')]), 'edges': len(E),
            'crossings': len(crossings),
            'max_crossings_per_edge': max(len(p) - 2 for p in P)}


if __name__ == '__main__':
    cert = json.load(open(sys.argv[1]))
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    print(json.dumps(check(cert, k)))
    print("OK: valid simple %d-planar drawing" % k)
