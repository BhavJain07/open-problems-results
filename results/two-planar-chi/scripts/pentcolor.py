#!/usr/bin/env python3
"""Exact chromatic number of optimal 2-planar graphs built from pentangulations.

Input: plantri planar_code file of pentangulations (all faces of length 5).
For each pentangulation P we form G(P): vertices of P, u~v iff u,v lie on a common
face (= skeleton edges + the pentagram of chords in every face).  If P is
3-connected, G(P) is simple with 5(n-2) edges, i.e. an optimal 2-planar graph.
chi(G(P)) is the cyclic chromatic number of P.

Usage: pentcolor.py file.pc [--kmax 7]  -> prints a histogram of chi and records
any graph with chi >= 7 (resp. 8) to stdout as JSON lines.
"""
import sys, json, itertools
from pysat.solvers import Cadical153


def read_planar_code(path):
    data = open(path, 'rb').read()
    hdr = b'>>planar_code<<'
    pos = len(hdr) if data.startswith(hdr) else 0
    while pos < len(data):
        n = data[pos]; pos += 1
        assert n != 0, "n>=256 not supported"
        rot = []
        for _ in range(n):
            nb = []
            while data[pos] != 0:
                nb.append(data[pos] - 1); pos += 1
            pos += 1
            rot.append(nb)
        yield rot


def faces_of(rot):
    """Trace faces of a rotation system (any consistent orientation)."""
    pos = {}
    for v, nb in enumerate(rot):
        for i, w in enumerate(nb):
            pos[(v, w)] = i
    seen = set(); faces = []
    for v, nb in enumerate(rot):
        for w in nb:
            if (v, w) in seen:
                continue
            f = []; a, b = v, w
            while (a, b) not in seen:
                seen.add((a, b)); f.append(a)
                i = pos[(b, a)]
                c = rot[b][(i - 1) % len(rot[b])]  # next edge around the face
                a, b = b, c
            faces.append(f)
    return faces


def face_clique_graph(rot):
    faces = faces_of(rot)
    E = set()
    for f in faces:
        for u, v in itertools.combinations(f, 2):
            assert u != v
            E.add((min(u, v), max(u, v)))
    return faces, sorted(E)


def colourable(n, E, k, fix=None):
    s = Cadical153()
    var = lambda v, c: v * k + c + 1
    for v in range(n):
        s.add_clause([var(v, c) for c in range(k)])
    for (u, v) in E:
        for c in range(k):
            s.add_clause([-var(u, c), -var(v, c)])
    if fix:
        for i, v in enumerate(fix):
            s.add_clause([var(v, i)])
    ok = s.solve()
    model = s.get_model() if ok else None
    s.delete()
    if ok:
        col = [next(c for c in range(k) if model[var(v, c) - 1] > 0) for v in range(n)]
        return col
    return None


def chi(n, E, fix, lo=5, hi=9):
    for k in range(lo, hi + 1):
        col = colourable(n, E, k, fix[:k] if fix else None)
        if col is not None:
            return k, col
    return None, None


def main():
    path = sys.argv[1]
    hist = {}
    cnt = 0
    for idx, rot in enumerate(read_planar_code(path)):
        n = len(rot)
        faces, E = face_clique_graph(rot)
        assert all(len(f) == 5 for f in faces), "not a pentangulation"
        simple = (len(E) == 5 * (n - 2))
        k, col = chi(n, E, faces[0])
        # verify colouring
        assert all(col[u] != col[v] for u, v in E)
        hist[(k, simple)] = hist.get((k, simple), 0) + 1
        if k >= 7:
            print(json.dumps({"file": path, "index": idx, "n": n, "chi": k,
                              "rot": rot}), flush=True)
        cnt += 1
    print(json.dumps({"file": path, "count": cnt,
                      "hist": {f"chi={k},simple={s}": c for (k, s), c in sorted(hist.items())}}),
          flush=True)


if __name__ == '__main__':
    main()
