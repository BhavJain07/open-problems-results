"""Independent enumeration of 8-point subsets of {0..4}^2 with no singly-determined direction,
up to translation and the 8 symmetries of the square (canonical form = min over images,
re-translated to the origin).  Different method from scripts/bases8.py: we enumerate ALL
8-subsets and canonicalise each (no min-x/min-y prefilter)."""
import itertools
from fractions import Fraction
from collections import Counter
pts = [(x, y) for x in range(5) for y in range(5)]
def slope(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    return 'inf' if dx == 0 else Fraction(dy, dx)
syms = [lambda x, y: (x, y), lambda x, y: (-x, y), lambda x, y: (x, -y), lambda x, y: (-x, -y),
        lambda x, y: (y, x), lambda x, y: (-y, x), lambda x, y: (y, -x), lambda x, y: (-y, -x)]
def canon(S):
    best = None
    for f in syms:
        T = [f(*p) for p in S]
        mx = min(p[0] for p in T); my = min(p[1] for p in T)
        T = tuple(sorted((p[0] - mx, p[1] - my) for p in T))
        if best is None or T < best: best = T
    return best
classes = set()
for S in itertools.combinations(pts, 8):
    c = Counter(slope(p, q) for p, q in itertools.combinations(S, 2))
    if len(c) == 1 or 1 in c.values():
        continue
    classes.add(canon(S))
print('classes:', len(classes))
mine = {tuple(sorted(tuple(map(int, t.split(','))) for t in l.split())) for l in open('results/all-even/results/bases8_5x5.txt') if l.strip()}
print('match results/bases8_5x5.txt:', mine == classes, len(mine))
