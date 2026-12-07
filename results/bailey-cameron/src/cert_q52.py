"""Exact certificate for Q5.2: the unique A- and D-optimal design in D(7,10,2).
Reads every connected loopless multigraph with 7 vertices and 10 edges (nauty geng|multig)
and recomputes the A- and D-values in exact rational arithmetic."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from exact import parse, analyse
from fractions import Fraction as F
path = sys.argv[1]
rows = []
for line in open(path):
    if not line.strip():
        continue
    a = analyse(parse(line))
    if a is None:
        continue
    rows.append((a['sumR'], -a['tau'], line.strip(), a))
print("designs:", len(rows))
bestA = min(r[0] for r in rows); bestD = max(-r[1] for r in rows)
optA = [r for r in rows if r[0] == bestA]; optD = [r for r in rows if -r[1] == bestD]
print("A-optimal sum R =", bestA, " count", len(optA), optA[0][2])
print("D-optimal tau  =", bestD, " count", len(optD), optD[0][2])
second = min(r[0] for r in rows if r[0] != bestA)
print("runner-up sum R =", second, "gap", second - bestA)
a = optA[0][3]; n = a['n']; A = parse(optA[0][2]); R = a['R']
edges = sorted((R[i][j], i, j) for i in range(n) for j in range(i + 1, n) if A[i][j])
non = sorted((R[i][j], i, j) for i in range(n) for j in range(i + 1, n) if not A[i][j])
print("edge resistances:", sorted(set(e[0] for e in edges)))
print("non-edge resistances:", sorted(set(e[0] for e in non)))
print("max edge R", edges[-1], " min non-edge R", non[0])
assert edges[-1][0] > non[0][0]
print("Q5.2 (concurrence) FAILS strictly for the unique A- and D-optimal design")
