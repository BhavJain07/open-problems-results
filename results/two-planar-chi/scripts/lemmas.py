#!/usr/bin/env python3
"""Small-graph 2-planarity lemmas via exhaustive drawing enumeration (draw_enum.py).

Tasks (argv[1]):
  validate  : reproduce known k-planarity facts (ABKS 2020 and classical):
              K_{3,6} 1-planar, K_{3,7} not; K_{4,4} 1-planar, K_{4,5} not;
              K_{4,6} 2-planar, K_{4,7}, K_{5,5} not.
  attach    : for each 2-planar drawing of K_7 (2 up to iso) and K_6 (6 up to iso),
              which vertex subsets S can a new vertex be joined to (2-planarly)?
  k8minus   : K_8 - e, K_8 - P_3, K_8 - 2K_2  (max edges of 2-planar 8-vertex graphs)
  case13    : the 5 graphs K_2 v H surviving the n=13 analysis
"""
import sys, json, itertools, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from draw_enum import Drawing, complete_drawings, drawings_of, dedupe
import networkx as nx


def kab(a, b):
    return a + b, [(i, a + j) for i in range(a) for j in range(b)]


def test(name, n, E, k=2):
    t = time.time()
    L, order = drawings_of(n, E, k=k, first_only=True)
    r = {'graph': name, 'k': k, 'n': n, 'm': len(E), 'kplanar': bool(L), 'time_s': round(time.time() - t, 1)}
    print(json.dumps(r), flush=True)
    return r, L


def main():
    task = sys.argv[1]
    out = []
    if task == 'validate':
        for (a, b, k, exp) in [(3, 6, 1, True), (3, 7, 1, False), (4, 4, 1, True), (4, 5, 1, False),
                               (4, 6, 2, True), (4, 7, 2, False), (5, 5, 2, False)]:
            n, E = kab(a, b)
            r, _ = test(f"K{a},{b}", n, E, k)
            r['expected'] = exp
            assert r['kplanar'] == exp, r
            out.append(r)
    elif task == 'attach':
        res = complete_drawings(7, k=2, verbose=False)
        for t in (6, 7):
            for i, D in enumerate(res[t]):
                ok_sizes = {}
                maxs = 0
                for s in range(t, 0, -1):
                    good = []
                    for S in itertools.combinations(range(t), s):
                        if next(D.insert_vertex(t, list(S), 2), None) is not None:
                            good.append(S)
                    ok_sizes[s] = len(good)
                    if good and s > maxs:
                        maxs = s
                r = {'K': t, 'drawing': i, 'crossings': sum(D.ncross) // 2,
                     'max_attach': maxs, 'num_insertable_subsets_by_size': ok_sizes}
                print(json.dumps(r), flush=True); out.append(r)
    elif task == 'k8minus':
        K8 = list(itertools.combinations(range(8), 2))
        for name, rem in [('K8-e', [(6, 7)]), ('K8-P3', [(5, 7), (6, 7)]), ('K8-2K2', [(4, 5), (6, 7)])]:
            E = [e for e in K8 if e not in rem]
            r, L = test(name, 8, E)
            if L:
                json.dump(L[0].to_json(), open(f'certs/{name}_2planar_drawing.json', 'w'), indent=0)
            out.append(r)
    elif task == 'case13':
        for line in open('results/h11_free.g6'):
            g6 = line.strip()
            H = nx.from_graph6_bytes(g6.encode())
            n = 13
            E = [(u + 2, v + 2) for u, v in H.edges()] + [(0, 1)] + [(a, v) for a in (0, 1) for v in range(2, 13)]
            r, L = test('K2+' + g6, n, E)
            out.append(r)
    json.dump(out, open(f'results/lemma_{task}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
