#!/usr/bin/env python3
"""Enumerate the possible Gallai decompositions of an 8-critical 2-planar graph on n <= 14 vertices.

Gallai (1963): a k-critical graph on at most 2k-2 vertices has disconnected complement.
So G = K_a v G_1 v ... v G_r, where a = #universal vertices and each G_i is k_i-critical
with connected complement (k_i >= 3, since K_1, K_2 are not such factors),
|G_i| = h_i >= 2k_i - 1 (Gallai again), and a + sum k_i = 8.
Edge lower bound for a k-critical graph on h vertices:
  k = 3: h (odd cycle);  k >= 4: Kostochka-Yancey (JCTB 2014)
  e >= ceil(((k+1)(k-2)h - k(k-3)) / (2(k-1))).
2-planar: m <= 5n - 10 (Pach-Toth 1997).
Prints each configuration that survives the edge count."""
import itertools, json, sys
from math import comb

def ky(k, h):
    if k == 3: return h
    return -(-((k + 1) * (k - 2) * h - k * (k - 3)) // (2 * (k - 1)))

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 14
out = []
def parts(total, minpart=3):
    if total == 0: yield (); return
    for p in range(minpart, total + 1):
        for rest in parts(total - p, p): yield (p,) + rest

for n in range(9, NMAX + 1):
    for a in range(0, 8):
        for ks in parts(8 - a):
            if a == 7 or (a + len(ks)) < 2: continue
            # sizes h_i >= 2k_i - 1
            rng = [range(2 * k - 1, n + 1) for k in ks]
            for hs in itertools.product(*rng):
                if a + sum(hs) != n: continue
                if any(hs[i] > hs[i + 1] for i in range(len(hs) - 1) if ks[i] == ks[i + 1]): continue
                m = comb(a, 2) + a * sum(hs) + sum(hs[i] * hs[j] for i in range(len(hs)) for j in range(i + 1, len(hs))) \
                    + sum(ky(k, h) for k, h in zip(ks, hs))
                if len(ks) + a < 2: continue  # connected complement (n >= 15) handled separately
                ok = m <= 5 * n - 10
                rec = {'n': n, 'a': a, 'factors': [{'k': k, 'h': h} for k, h in zip(ks, hs)], 'min_edges': m, 'max_edges': 5 * n - 10, 'survives': ok}
                out.append(rec)
                if ok: print(json.dumps(rec))
json.dump(out, open(__file__.rsplit('/', 2)[0] + '/results/gallai_cases.json', 'w'), indent=1)
print(len(out), 'configurations,', sum(r['survives'] for r in out), 'survive the edge count')
