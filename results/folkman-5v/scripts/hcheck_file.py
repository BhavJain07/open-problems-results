#!/usr/bin/env python3
"""hcheck_file.py G.edges : report K4 count status and an H-copy (H = K_{2,3}+e) if any."""
import sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from hfree import find_H, has_K4
n, *_ = open(sys.argv[1]).readline().split(); n = int(n)
adj = [0]*n
for l in list(open(sys.argv[1]))[1:]:
    u, v = map(int, l.split()); adj[u] |= 1 << v; adj[v] |= 1 << u
print(sys.argv[1], 'K4:', has_K4(adj), 'H-copy:', find_H(adj))
