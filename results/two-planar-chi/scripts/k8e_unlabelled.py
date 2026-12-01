#!/usr/bin/env python3
"""K_8 - e via the two unlabelled 2-planar drawings of K_7: try every way to add an
8th vertex adjacent to 6 of the 7 vertices.  Also prints the maximum number of K_7
vertices a new vertex can be joined to."""
import sys, json, itertools
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from draw_enum import complete_drawings
res = complete_drawings(7, k=2, verbose=True)
out = []
for i, D in enumerate(res[7]):
    for x in range(7):
        nb = [u for u in range(7) if u != x]
        cnt = sum(1 for _ in D.insert_vertex(7, nb, 2))
        out.append({'K7_drawing': i, 'excluded_vertex': x, 'extensions': cnt})
        print(json.dumps(out[-1]), flush=True)
print("K8-e 2-planar:", any(r['extensions'] for r in out))
