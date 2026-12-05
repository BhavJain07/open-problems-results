#!/usr/bin/env python3
"""dump_polar.py q kind out : write polarity graph as 'N M' then edge lines."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from polar import polarity_graph
q, kind, out = int(sys.argv[1]), sys.argv[2], sys.argv[3]
N, adj, ab = polarity_graph(q, kind)
E = [(i, j) for i in range(N) for j in adj[i] if i < j]
with open(out, 'w') as f:
    f.write('%d %d\n' % (N, len(E)))
    for i, j in E: f.write('%d %d\n' % (i, j))
