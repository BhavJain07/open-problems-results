#!/usr/bin/env python3
"""alpha_cnf.py k edges_file [fixvertex] > f.cnf : CNF satisfiable iff graph has an independent set of size k.
Encoding: x_v (v+1), edge clauses (-x_u -x_v), AtLeast-k via sequential counter (pysat CardEnc).
If fixvertex is given, adds unit clause x_fix (valid w.l.o.g. for vertex-transitive graphs)."""
import sys
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
k = int(sys.argv[1])
with open(sys.argv[2]) as f:
    n, m = map(int, f.readline().split()); E = [tuple(map(int, f.readline().split())) for _ in range(m)]
pool = IDPool(start_from=n + 1)
cls = [[-(u + 1), -(v + 1)] for u, v in E]
cls += CardEnc.atleast(lits=list(range(1, n + 1)), bound=k, vpool=pool, encoding=EncType.seqcounter).clauses
if len(sys.argv) > 3: cls.append([int(sys.argv[3]) + 1])
nv = max(max(abs(l) for l in c) for c in cls)
print(f"p cnf {nv} {len(cls)}")
for c in cls: print(' '.join(map(str, c)) + ' 0')
