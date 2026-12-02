# CEGAR search: edge-colouring of K_{n,n} with k colours, containing a fixed PC cycle factor
# (cycle lengths 2*parts), and with NO properly coloured Hamiltonian path.
import sys, itertools, time
from pysat.solvers import Cadical153
from pysat.card import CardEnc

def run(n, k, parts, maxit=10**7, paths=()):
    # parts: cycle half-lengths; paths: half-lengths of PC paths (a..b) placed first
    assert sum(parts) + sum(paths) == n
    vid = [0]
    def new():
        vid[0] += 1; return vid[0]
    X = {(i, j, c): new() for i in range(n) for j in range(n) for c in range(k)}
    S = Cadical153()
    for i in range(n):
        for j in range(n):
            S.add_clause([X[i, j, c] for c in range(k)])
            for c in range(k):
                for d in range(c+1, k):
                    S.add_clause([-X[i, j, c], -X[i, j, d]])
    # vertices: ('a',i) ('b',j); edge key (i,j)
    # eq vars for adjacent edge pairs
    EQ = {}
    def eq(e, f):
        key = (min(e, f), max(e, f))
        if key in EQ: return EQ[key]
        v = new(); EQ[key] = v
        # v -> OR_c (xe_c & xf_c); (xe_c & xf_c) -> v
        ys = []
        for c in range(k):
            y = new(); ys.append(y)
            S.add_clause([-y, X[e[0], e[1], c]]); S.add_clause([-y, X[f[0], f[1], c]])
            S.add_clause([y, -X[e[0], e[1], c], -X[f[0], f[1], c]])
            S.add_clause([v, -X[e[0], e[1], c], -X[f[0], f[1], c]])
        S.add_clause([-v] + ys)
        return v
    # cycle factor
    s = 0; cyc_edges = []
    for p in paths:
        seq = []
        for t in range(p):
            seq.append((s+t, s+t))
            if t < p-1: seq.append((s+t+1, s+t))
        for t in range(len(seq)-1):
            S.add_clause([-eq(seq[t], seq[t+1])])
        cyc_edges.append(seq)
        s += p
    for p in parts:
        seq = []
        for t in range(p):
            seq.append((s+t, s+t))            # a_{s+t} b_{s+t}
            seq.append((s+(t+1) % p, s+t))    # b_{s+t} a_{s+t+1}
        L = len(seq)
        for t in range(L):
            S.add_clause([-eq(seq[t], seq[(t+1) % L])])
        cyc_edges.append(seq)
        s += p
    # colour symmetry: first cycle edge colour 0, second colour 1
    S.add_clause([X[cyc_edges[0][0][0], cyc_edges[0][0][1], 0]])
    S.add_clause([X[cyc_edges[0][1][0], cyc_edges[0][1][1], 1]])
    it = 0; t0 = time.time()
    while S.solve():
        it += 1
        m = set(l for l in S.get_model() if l > 0)
        col = [[next(c for c in range(k) if X[i, j, c] in m) for j in range(n)] for i in range(n)]
        P = find_pchp(n, col)
        if P is None:
            print('FOUND', n, k, parts, 'iters', it, flush=True)
            for r in col: print(' '.join(map(str, r)))
            return col
        # P: list of edges (i,j) in order
        S.add_clause([eq(P[t], P[t+1]) for t in range(len(P)-1)])
        if it % 2000 == 0:
            print('it', it, 'time %.0f' % (time.time()-t0), flush=True)
        if it >= maxit: break
    print('UNSAT/none', n, k, parts, 'iters', it, 'time %.0f' % (time.time()-t0), flush=True)
    return None

def find_pchp(n, col):
    # Hamiltonian path alternating A/B, start in A (n=m so ends in B), PC.
    usedA = [False]*n; usedB = [False]*n
    path = []
    sys.setrecursionlimit(10000)
    def dfs(side, v, lastc, depth):
        if depth == 2*n - 1:
            return True
        if side == 0:  # at a_v, go to some b_j
            for j in range(n):
                if not usedB[j] and col[v][j] != lastc:
                    usedB[j] = True; path.append((v, j))
                    if dfs(1, j, col[v][j], depth+1): return True
                    usedB[j] = False; path.pop()
        else:
            for i in range(n):
                if not usedA[i] and col[i][v] != lastc:
                    usedA[i] = True; path.append((i, v))
                    if dfs(0, i, col[i][v], depth+1): return True
                    usedA[i] = False; path.pop()
        return False
    for a in range(n):
        usedA[a] = True
        if dfs(0, a, -1, 0): return list(path)
        usedA[a] = False
    return None

if __name__ == '__main__':
    n = int(sys.argv[1]); k = int(sys.argv[2]); parts = [int(x) for x in sys.argv[3].split(',') if x]
    paths = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else []
    run(n, k, parts, paths=paths)

# fast C replacement (validated)
find_pchp_py = find_pchp
def _valid(n, col, P):
    if len(P) != 2*n-1: return False
    A = [P[0][0]] + [P[t][0] for t in range(1, len(P), 2)]
    B = [P[t][1] for t in range(0, len(P), 2)]
    if sorted(A) != list(range(n)) or sorted(B) != list(range(n)): return False
    for t in range(len(P)-1):
        e, f = P[t], P[t+1]
        if not (e[0] == f[0] or e[1] == f[1]): return False
        if col[e[0]][e[1]] == col[f[0]][f[1]]: return False
    return True
try:
    import fastpath
    import satpath
    def find_pchp(n, col):
        try:
            P = fastpath.find_pchp(n, col)
        except RuntimeError:
            P = satpath.sat_pchp(n, col)
        if P is not None: assert _valid(n, col, P)
        return P
except OSError:
    pass
