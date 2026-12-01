#!/usr/bin/env python3
"""arrow_cnf.py G.edges out.cnf : CNF that is SAT iff edges of G can be 2-coloured with no
monochromatic triangle (i.e. UNSAT iff G -> (3,3)^e). Variable i = edge i (true=red).
Symmetry breaking: edge 1 is red (colour swap)."""
import sys, itertools
def read(p):
    with open(p) as f:
        n, m = map(int, f.readline().split())
        ed = [tuple(sorted(map(int, l.split()))) for l in f if l.strip()]
    return n, ed
if __name__ == '__main__':
    n, ed = read(sys.argv[1])
    eid = {e: i+1 for i, e in enumerate(ed)}
    A = [set() for _ in range(n)]
    for u, v in ed: A[u].add(v); A[v].add(u)
    cl = []
    for u, v in ed:
        for w in A[u] & A[v]:
            if w > v:
                a, b, c = eid[(u, v)], eid[(min(u, w), max(u, w))], eid[(min(v, w), max(v, w))]
                cl.append((a, b, c)); cl.append((-a, -b, -c))
    cl.append((1,))
    with open(sys.argv[2], 'w') as f:
        f.write('p cnf %d %d\n' % (len(ed), len(cl)))
        for c in cl: f.write(' '.join(map(str, c)) + ' 0\n')
    print('n=%d m=%d triangles=%d' % (n, len(ed), (len(cl)-1)//2))
