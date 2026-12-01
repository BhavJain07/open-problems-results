"""Build G0 (gadget on a base graph), compute Aut(G0) with pynauty, its vertex orbits and orbitals,
and run the C orbital lottery (orblot)."""
import sys, os, subprocess, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bases import *
import pynauty

def aut_data(n, E):
    adjd = collections.defaultdict(list)
    for a, b in E: adjd[a].append(b); adjd[b].append(a)
    g = pynauty.Graph(n, adjacency_dict={v: adjd[v] for v in range(n)})
    gens, grpsize1, grpsize2, orbits, numorb = pynauty.autgrp(g)
    return gens, orbits, grpsize2

def orbitals(n, gens, E, maxdist, dist):
    """Union-find over unordered pairs under gens. Returns list of (is_edge, d, pairs)."""
    parent = {}
    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x]); x = parent[x]
        return x
    def union(a, b):
        a, b = find(a), find(b)
        if a != b: parent[a] = b
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n) if dist[i][j] <= maxdist]
    for (i, j) in pairs:
        for g in gens:
            a, b = g[i], g[j]
            union((i, j), (min(a, b), max(a, b)))
    cls = collections.defaultdict(list)
    for p in pairs: cls[find(p)].append(p)
    Es = set(E)
    out = []
    for k, ps in cls.items():
        out.append((ps[0] in Es, dist[ps[0][0]][ps[0][1]], sorted(ps)))
    out.sort(key=lambda t: (t[1], len(t[2])))
    return out

def apsp(n, E):
    adj = [[] for _ in range(n)]
    for a, b in E: adj[a].append(b); adj[b].append(a)
    D = []
    for s in range(n):
        d = [-1] * n; d[s] = 0; q = [s]
        for x in q:
            for y in adj[x]:
                if d[y] < 0: d[y] = d[x] + 1; q.append(y)
        D.append(d)
    return D

def run(n, E, maxdist=3, maxk=2, nearthr=30, include_edges=True, label='', maxedges=1<<40):
    gens, orbits, gs = aut_data(n, E)
    orb = collections.defaultdict(list)
    for v, o in enumerate(orbits): orb[o].append(v)
    reps = sorted(((len(vs), vs[0]) for vs in orb.values()), reverse=True)
    D = apsp(n, E)
    ols = orbitals(n, gens, E, maxdist, D)
    ols = [o for o in ols if (not o[0]) or include_edges]
    print(f"# {label} n={n} |Aut|={gs:.4g} vertex-orbits={[s for s,_ in reps]} orbitals(<= {maxdist})={len(ols)}", flush=True)
    for i, (ise, d, ps) in enumerate(ols):
        print(f"#  orbital {i}: {'edge' if ise else 'nonedge'} dist={d} size={len(ps)}")
    inp = [f"{n} {len(E)}"] + [f"{a} {b}" for a, b in E]
    inp.append(str(len(reps))); inp += [f"{v} {s}" for s, v in reps]
    inp.append(str(len(ols)))
    for ise, d, ps in ols:
        inp.append(f"{0 if ise else 1} {len(ps)} " + " ".join(f"{a} {b}" for a, b in ps))
    res = subprocess.run([os.path.join(HERE, 'orblot'), str(maxk), str(nearthr), str(maxedges)], input="\n".join(inp) + "\n", capture_output=True, text=True)
    sys.stdout.write(res.stdout); sys.stderr.write(res.stderr); sys.stdout.flush()
    return ols

if __name__ == '__main__':
    pass
