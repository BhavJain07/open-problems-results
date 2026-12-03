#!/usr/bin/env python3
"""Write R random maximal packings of K_n^3 (random greedy), one per line. Usage: randcuts.py n R seed out"""
import sys, random
from itertools import combinations
n, R, seed, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
rng = random.Random(seed)
quads = list(combinations(range(n), 4))
with open(out, 'w') as f:
    for _ in range(R):
        rng.shuffle(quads)
        used = set(); P = []
        for q in quads:
            ts = [tuple(sorted(set(q) - {v})) for v in q]
            if not any(t in used for t in ts):
                P.append(q); used.update(ts)
        f.write(' '.join('.'.join(map(str, q)) for q in sorted(P)) + '\n')
