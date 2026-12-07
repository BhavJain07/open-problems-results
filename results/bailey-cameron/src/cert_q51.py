"""Exact certificates for Q5.1 counterexamples (max effective resistance not attained at a diameter pair)."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from exact import parse, analyse

def check(name, g):
    A = parse(g); a = analyse(A); n = a['n']; R = a['R']; D = a['D']
    diam = max(max(r) for r in D)
    mx = max(R[i][j] for i in range(n) for j in range(i + 1, n))
    mxd = max(R[i][j] for i in range(n) for j in range(i + 1, n) if D[i][j] == diam)
    arg = [(i, j, D[i][j]) for i in range(n) for j in range(i + 1, n) if R[i][j] == mx]
    print(f"{name}: v={n} b={sum(map(sum, A))//2} diam={diam} maxR={mx} at {arg}; max R over diameter pairs={mxd}")
    assert mxd < mx

check("K_{2,3} + two leaves on a hub (smallest simple, graph6 F?Bfo)", "F?Bfo")
check("4-cycle, multiplicities 3,2,1,2 (smallest multigraph)", "4 4  0 2 3 0 3 2 1 2 2 1 3 1")
# Bailey-Cameron 2011 example: cube + 2 leaves on vertex 0
cube = [(i, i ^ (1 << k)) for i in range(8) for k in range(3) if i < i ^ (1 << k)]
edges = cube + [(0, 8), (0, 9)]
check("cube + two leaves (Bailey-Cameron 2011, Example 2)", f"10 {len(edges)}  " + " ".join(f"{a} {b} 1" for a, b in edges))
# unbounded family: 5 layers of size m, consecutive layers complete bipartite, two leaves at a middle vertex
for m in (2, 3, 4, 6):
    L = [[k * m + i for i in range(m)] for k in range(5)]
    E = [(a, b) for k in range(4) for a in L[k] for b in L[k + 1]]
    c = L[2][0]; p, q = 5 * m, 5 * m + 1
    E += [(c, p), (c, q)]
    A = parse(f"{5*m+2} {len(E)}  " + " ".join(f"{a} {b} 1" for a, b in E))
    a = analyse(A); n = a['n']; R = a['R']; D = a['D']
    diam = max(max(r) for r in D)
    mxd = max(R[i][j] for i in range(n) for j in range(i + 1, n) if D[i][j] == diam)
    mx = max(R[i][j] for i in range(n) for j in range(i + 1, n))
    print(f"layered m={m}: v={n} diam={diam} maxR={mx} (pendant pair, distance 2) maxR_diam={mxd} ratio={float(mx/mxd):.3f}  bound 2/m+2/m^2={2/m+2/m/m:.4f}")
    assert mxd < mx
