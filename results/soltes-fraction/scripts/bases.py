"""Base graphs (adjacency lists) and the hub-gadget construction.  Pure Python, no deps."""
import itertools, subprocess, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- finite fields GF(q), q = p^e small ----------
def gf(q):
    """Return (elements 0..q-1, add table, mul table) for GF(q)."""
    p = next(x for x in range(2, q + 1) if q % x == 0)
    e = 0; t = q
    while t > 1: t //= p; e += 1
    if e == 1:
        add = [[(a + b) % p for b in range(q)] for a in range(q)]
        mul = [[(a * b) % p for b in range(q)] for a in range(q)]
        return add, mul
    # find irreducible monic poly of degree e over GF(p)
    def polymulmod(a, b, mod):
        # a,b lists of coeffs (low first), length e
        res = [0] * (2 * e - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                res[i + j] = (res[i + j] + x * y) % p
        for k in range(2 * e - 2, e - 1, -1):
            c = res[k]
            if c:
                for i in range(e + 1):
                    res[k - e + i] = (res[k - e + i] - c * mod[i]) % p
        return res[:e]
    def to(x): return [(x // p ** i) % p for i in range(e)]
    def fr(v): return sum(c * p ** i for i, c in enumerate(v))
    for cand in itertools.product(range(p), repeat=e):
        mod = list(cand) + [1]
        # irreducible iff no roots and (for e<=3) enough; for e=2,3 no-root test suffices
        if any(sum(mod[i] * pow(x, i, p) for i in range(e + 1)) % p == 0 for x in range(p)):
            continue
        if e > 3: raise NotImplementedError
        break
    add = [[fr([(x + y) % p for x, y in zip(to(a), to(b))]) for b in range(q)] for a in range(q)]
    mul = [[fr(polymulmod(to(a), to(b), mod)) for b in range(q)] for a in range(q)]
    return add, mul

def pg2_incidence(q):
    """Incidence graph of PG(2,q): points 0..v-1, lines v..2v-1."""
    add, mul = gf(q)
    pts = []
    for x in itertools.product(range(q), repeat=3):
        if any(x):
            # normalise: first nonzero coordinate = 1
            f = next(c for c in x if c)
            inv = next(t for t in range(1, q) if mul[f][t] == 1)
            y = tuple(mul[inv][c] for c in x)
            if y not in pts: pts.append(y)
    v = len(pts)
    idx = {p: i for i, p in enumerate(pts)}
    adj = [[] for _ in range(2 * v)]
    for i, P in enumerate(pts):
        for j, L in enumerate(pts):
            s = 0
            for a, b in zip(P, L): s = add[s][mul[a][b]]
            if s == 0:
                adj[i].append(v + j); adj[v + j].append(i)
    return adj

def gq_symplectic(q):
    """Incidence graph of W(q): points of PG(3,q), totally isotropic lines of the symplectic form."""
    add, mul = gf(q)
    neg = [next(t for t in range(q) if add[a][t] == 0) for a in range(q)]
    def norm(x):
        f = next(c for c in x if c)
        inv = next(t for t in range(1, q) if mul[f][t] == 1)
        return tuple(mul[inv][c] for c in x)
    pts = sorted({norm(x) for x in itertools.product(range(q), repeat=4) if any(x)})
    idx = {p: i for i, p in enumerate(pts)}
    def form(x, y):  # x0y1 - x1y0 + x2y3 - x3y2
        s = 0
        s = add[s][mul[x[0]][y[1]]]; s = add[s][neg[mul[x[1]][y[0]]]]
        s = add[s][mul[x[2]][y[3]]]; s = add[s][neg[mul[x[3]][y[2]]]]
        return s
    lines = set()
    for i, P in enumerate(pts):
        for j in range(i + 1, len(pts)):
            Q = pts[j]
            if form(P, Q) == 0:
                # line spanned by P,Q: all a P + b Q
                L = set()
                for a in range(q):
                    for b in range(q):
                        if a or b:
                            L.add(idx[norm(tuple(add[mul[a][x]][mul[b][y]] for x, y in zip(P, Q)))])
                lines.add(frozenset(L))
    lines = sorted(lines, key=sorted)
    v = len(pts)
    adj = [[] for _ in range(v + len(lines))]
    for j, L in enumerate(lines):
        for i in L:
            adj[i].append(v + j); adj[v + j].append(i)
    return adj

def gadget(adj, F='clique', r=1, hubF=False):
    """Replace each vertex v by ports (one per incident arc) + r hubs adjacent to all ports.
    F: 'clique' | 'empty' | ('cycle') along adjacency-list order.  Returns (n, edges, info)."""
    N = len(adj)
    base = []; off = 0
    port = {}
    for v in range(N):
        base.append(off)
        for k, u in enumerate(adj[v]):
            port[(v, u)] = off + k
        off += len(adj[v]) + r
    n = off
    E = set()
    for v in range(N):
        d = len(adj[v]); b = base[v]
        for k, u in enumerate(adj[v]):
            a, c = port[(v, u)], port[(u, v)]
            if a < c: E.add((a, c))
        if F == 'clique':
            for i in range(d):
                for j in range(i + 1, d): E.add((b + i, b + j))
        elif F == 'cycle':
            for i in range(d): E.add(tuple(sorted((b + i, b + (i + 1) % d))))
        for t in range(r):
            for i in range(d): E.add((b + i, b + d + t))
        if hubF:
            for t in range(r):
                for t2 in range(t + 1, r): E.add((b + d + t, b + d + t2))
    return n, sorted(E), base

def evaluate(n, edges, queries):
    inp = f"{n} {len(edges)}\n" + "\n".join(f"{a} {b}" for a, b in edges) + f"\n{len(queries)}\n" + " ".join(map(str, queries)) + "\n"
    out = subprocess.run([os.path.join(HERE, 'evalg')], input=inp, capture_output=True, text=True).stdout.split("\n")
    W = int(out[0].split()[1]); res = {}
    for line in out[1:]:
        if not line.strip(): continue
        parts = line.split()
        res[int(parts[0])] = None if parts[1] == 'disc' else int(parts[2])
    return W, res

# ---------- more base graphs ----------
def odd_graph(k, doubled=False):
    """Odd graph O_k: (k-1)-subsets of [2k-1], adjacent iff disjoint (degree k).
    doubled: bipartite double: (k-1)-subsets vs k-subsets, adjacent iff containment."""
    m = 2 * k - 1
    A = [frozenset(c) for c in itertools.combinations(range(m), k - 1)]
    if not doubled:
        idx = {a: i for i, a in enumerate(A)}
        adj = [[] for _ in A]
        for i, a in enumerate(A):
            for j, b in enumerate(A):
                if not (a & b): adj[i].append(j)
        return adj
    B = [frozenset(c) for c in itertools.combinations(range(m), k)]
    adj = [[] for _ in range(len(A) + len(B))]
    for i, a in enumerate(A):
        for j, b in enumerate(B):
            if a <= b: adj[i].append(len(A) + j); adj[len(A) + j].append(i)
    return adj

def hoffman_singleton():
    # Robertson construction: pentagons P_h and pentagrams Q_i, vertex j of P_h ~ vertex h*i+j of Q_i
    adj = [[] for _ in range(50)]
    P = lambda h, j: 5 * h + j
    Q = lambda i, j: 25 + 5 * i + j
    def e(a, b): adj[a].append(b); adj[b].append(a)
    for h in range(5):
        for j in range(5):
            e(P(h, j), P(h, (j + 1) % 5)); e(Q(h, j), Q(h, (j + 2) % 5))
    for h in range(5):
        for j in range(5):
            for i in range(5):
                e(P(h, j), Q(i, (h * i + j) % 5))
    return adj

def from_edges(n, E):
    adj = [[] for _ in range(n)]
    for a, b in E: adj[a].append(b); adj[b].append(a)
    return adj

def decorated(adj, F=1, r=1, hubB=False, hubC=False, hubK=False):
    """Hub gadget with symmetric decorations. Returns (n, edges, portidx dict, hubs list-of-lists)."""
    N = len(adj); off = 0; port = {}; base = []; hubs = []
    for v in range(N):
        base.append(off)
        for k, u in enumerate(adj[v]): port[(v, u)] = off + k
        hubs.append([off + len(adj[v]) + t for t in range(r)])
        off += len(adj[v]) + r
    E = set()
    def add(a, b):
        if a != b: E.add((min(a, b), max(a, b)))
    for v in range(N):
        P = [port[(v, u)] for u in adj[v]]
        for u in adj[v]: add(port[(v, u)], port[(u, v)])
        if F:
            for i in range(len(P)):
                for j in range(i + 1, len(P)): add(P[i], P[j])
        for h in hubs[v]:
            for p in P: add(h, p)
        if hubK:
            for a in range(r):
                for b in range(a + 1, r): add(hubs[v][a], hubs[v][b])
        for u in adj[v]:
            if hubB:
                for t in range(r): add(hubs[v][t], hubs[u][t])
            if hubC:
                for t in range(r): add(hubs[v][t], port[(u, v)])
    return off, sorted(E), port, hubs

def wenger(m, q):
    """Wenger graph W_m(q): points (p1..p_{m+1}) ~ lines [l1..l_{m+1}] iff l_k + p_k = l_1 * p_1^(k-1), k=2..m+1."""
    add, mul = gf(q)
    neg = [next(t for t in range(q) if add[a][t] == 0) for a in range(q)]
    pts = list(itertools.product(range(q), repeat=m + 1))
    idx = {p: i for i, p in enumerate(pts)}
    V = len(pts)
    adj = [[] for _ in range(2 * V)]
    for j, L in enumerate(pts):
        for p1 in range(q):
            P = [p1]; pw = 1
            for k in range(2, m + 2):
                pw = mul[pw][p1] if k > 2 else p1
                # p_k = l_1 * p_1^(k-1) - l_k
                P.append(add[mul[L[0]][pw]][neg[L[k - 1]]])
            i = idx[tuple(P)]
            adj[i].append(V + j); adj[V + j].append(i)
    return adj

def pg2_antiflag_biaffine(q):
    """PG(2,q) incidence graph minus a point P, a line L (P not on L), all lines through P and points on L."""
    adj = pg2_incidence(q); v = len(adj) // 2
    P = 0
    L = next(j for j in range(v, 2 * v) if P not in adj[j])
    drop = {P, L} | set(adj[P]) | set(adj[L])
    keep = [x for x in range(2 * v) if x not in drop]
    ren = {x: i for i, x in enumerate(keep)}
    return [[ren[y] for y in adj[x] if y in ren] for x in keep]

def decorated_sides(adj, side, FP=1, FL=1, rP=1, rL=0):
    """Hub gadget where side[v] in {0,1}; vertices on side 0 get (FP, rP), side 1 get (FL, rL)."""
    N = len(adj); off = 0; port = {}; hubs = []
    for v in range(N):
        for k, u in enumerate(adj[v]): port[(v, u)] = off + k
        r = rP if side[v] == 0 else rL
        hubs.append([off + len(adj[v]) + t for t in range(r)])
        off += len(adj[v]) + r
    E = set()
    def add(a, b):
        if a != b: E.add((min(a, b), max(a, b)))
    for v in range(N):
        P = [port[(v, u)] for u in adj[v]]
        F = FP if side[v] == 0 else FL
        for u in adj[v]: add(port[(v, u)], port[(u, v)])
        if F:
            for i in range(len(P)):
                for j in range(i + 1, len(P)): add(P[i], P[j])
        for h in hubs[v]:
            for p in P: add(h, p)
    return off, sorted(E), port, hubs
