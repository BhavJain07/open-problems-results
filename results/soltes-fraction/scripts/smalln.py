"""Exhaustive check of all connected graphs on n <= NMAX vertices: maximum Soltes fraction.
Graphs generated up to isomorphism by vertex augmentation + pynauty canonical certificates."""
import sys, os
import pynauty

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 9

def cert(n, adjm):
    g = pynauty.Graph(n, adjacency_dict={v: [u for u in range(n) if adjm[v] >> u & 1] for v in range(n)})
    return pynauty.certificate(g)

def wiener(n, adjm, alive):
    tot = 0; cnt = bin(alive).count('1')
    for s in range(n):
        if not alive >> s & 1: continue
        seen = 1 << s; front = seen; d = 0
        while front:
            nf = 0; f = front
            while f:
                x = (f & -f).bit_length() - 1; f &= f - 1; nf |= adjm[x]
            nf &= alive & ~seen; d += 1; tot += d * bin(nf).count('1'); seen |= nf; front = nf
        if bin(seen).count('1') != cnt: return None
    return tot // 2

def soltes_count(n, adjm):
    full = (1 << n) - 1
    W = wiener(n, adjm, full)
    if W is None: return None
    c = 0
    for v in range(n):
        w = wiener(n, adjm, full & ~(1 << v))
        if w is not None and w == W: c += 1
    return c

graphs = [[0]]  # n=1
out = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'smalln.txt'), 'w')
for n in range(2, NMAX + 1):
    seen = set(); new = []
    for adjm in graphs:
        for S in range(1 << (n - 1)):
            a = list(adjm) + [S]
            for u in range(n - 1):
                if S >> u & 1: a[u] |= 1 << (n - 1)
            c = cert(n, a)
            if c in seen: continue
            seen.add(c); new.append(a)
    graphs = new
    best = 0; bestg = []; nconn = 0; hist = {}
    for a in graphs:
        k = soltes_count(n, a)
        if k is None: continue
        nconn += 1; hist[k] = hist.get(k, 0) + 1
        if k > best: best = k; bestg = [a]
        elif k == best: bestg.append(a)
    line = f"n={n} graphs={len(graphs)} connected={nconn} max_soltes={best} ({len(bestg)} graphs) hist={dict(sorted(hist.items()))} any_frac>4/5={'YES' if 5*best > 4*n else 'no'}"
    print(line, flush=True); out.write(line + "\n")
    for a in bestg[:5]:
        out.write("   edges: " + " ".join(f"{u}-{v}" for u in range(n) for v in range(u + 1, n) if a[u] >> v & 1) + "\n")
    out.flush()
