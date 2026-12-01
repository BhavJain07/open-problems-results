#!/usr/bin/env python3
"""model_to_colouring.py G.edges solver.out out.col : edge i (1-based, file order) gets colour R/B."""
import sys
ed = [l.split() for l in list(open(sys.argv[1]))[1:] if l.strip()]
vals = {}
for l in open(sys.argv[2]):
    if l.startswith('v'):
        for t in l.split()[1:]:
            x = int(t)
            if x: vals[abs(x)] = x > 0
with open(sys.argv[3], 'w') as f:
    for i, (u, v) in enumerate(ed, 1): f.write('%s %s %s\n' % (u, v, 'R' if vals.get(i, False) else 'B'))
