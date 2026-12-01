"""Exact search over subsets of the unit triangular lattice Z[w].

For each Loeschian value N = a^2+ab+b^2 (squared diameter bound), compute
M(N) = max #lattice points with all pairwise squared distances <= N, and all maximum
sets up to lattice congruence (12-element point group + translations).
Exact integer arithmetic: point (a,b) = a + b*w, |(a,b)|^2 = a^2+ab+b^2... careful:
with w = e^{i pi/3}, |a + b w|^2 = a^2 + ab + b^2.

Output: for each n, the smallest N with M(N) >= n is the best lattice diameter^2 for n
(a subset of a maximum set of size M(N) also has diameter^2 <= N).
"""
import sys, json
import networkx as nx

def norm(a, b):
    return a * a + a * b + b * b

def loeschian(limit):
    s = set()
    for a in range(0, 20):
        for b in range(0, 20):
            v = norm(a, b)
            if 0 < v <= limit:
                s.add(v)
    return sorted(s)

# point group of the triangular lattice in (a,b) coords: rotation by 60deg: (a,b)->(-b,a+b); reflection (a,b)->(b,a)
def rot(p):
    a, b = p
    return (-b, a + b)

def refl(p):
    a, b = p
    return (b, a)

def canon(S):
    best = None
    cur = list(S)
    for r in range(2):
        for k in range(6):
            mn = min(cur)
            T = tuple(sorted((a - mn[0], b - mn[1]) for a, b in cur))
            if best is None or T < best:
                best = T
            cur = [rot(p) for p in cur]
        cur = [refl(p) for p in cur]
    return best

def max_sets(N):
    # points p with origin as lexicographic minimum (in (a,b) order) of the set
    R = 0
    while True:
        R += 1
        if R * R > 4 * N + 4:
            break
    pts = []
    for a in range(-R, R + 1):
        for b in range(-R, R + 1):
            if norm(a, b) <= N and (a, b) > (0, 0):
                pts.append((a, b))
    G = nx.Graph()
    G.add_nodes_from(range(len(pts)))
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            if norm(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) <= N:
                G.add_edge(i, j)
    best = 0
    sets = set()
    for C in nx.find_cliques(G):
        k = len(C) + 1
        if k > best:
            best = k; sets = set()
        if k == best:
            sets.add(canon([(0, 0)] + [pts[i] for i in C]))
    return best, sets

if __name__ == "__main__":
    limit = int(sys.argv[1])
    out = open(sys.argv[2], "w")
    for N in loeschian(limit):
        M, S = max_sets(N)
        rec = {"N": N, "M": M, "count": len(S), "sets": [list(map(list, s)) for s in S]}
        out.write(json.dumps(rec) + "\n"); out.flush()
        print(f"N={N} D={N**0.5:.4f} M={M} maxsets_up_to_congruence={len(S)}", flush=True)
