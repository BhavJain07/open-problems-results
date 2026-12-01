"""Turn a COLLISION line of search.c / verify.c / weak.c into an explicit pair (JSON).
graph code: bit k <-> k-th pair (i<j) in lexicographic order; sigma: bit e = 1 <-> e-th edge negative;
signature of switching set A: sigma XOR cut(A)."""
import json, re, sys
n = int(sys.argv[1]); line = sys.argv[2]
code = int(re.search(r"graph=(\d+)", line).group(1))
sigma = int(re.search(r"sigma=([0-9a-f]+)", line).group(1), 16)
As = [int(a) for a in re.findall(r" A=(\d+)", line)][:2]
pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
edges = [p for k, p in enumerate(pairs) if code >> k & 1]
def signed(A):
    out = []
    for e, (u, v) in enumerate(edges):
        neg = (sigma >> e & 1) ^ ((A >> u & 1) ^ (A >> v & 1))
        out.append([u, v, -1 if neg else 1])
    return out
print(json.dumps({"n": n, "G1": signed(As[0]), "G2": signed(As[1])}))
