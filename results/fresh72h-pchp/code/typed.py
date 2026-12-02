# CEGAR in the family: each cycle i has a colour pair S_i; every edge between cycles i,j
# must have a colour in S_i & S_j (vertices see only their pair's colours).
import sys, time
from pysat.solvers import Cadical153
import cegar
TYPES = {'a': (0, 1), 'b': (1, 2), 'c': (2, 0)}
def run(spec, maxit=10**7, tl=1500):
    parts = [int(x[:-1]) for x in spec]; typ = [TYPES[x[-1]] for x in spec]
    n = sum(parts); owner = []
    for i, p in enumerate(parts): owner += [i]*p
    vid = [0]
    def new():
        vid[0] += 1; return vid[0]
    S = Cadical153()
    X = {}
    for i in range(n):
        for j in range(n):
            allowed = set(typ[owner[i]]) & set(typ[owner[j]])
            assert allowed, spec
            for c in range(3):
                X[i, j, c] = new()
                if c not in allowed: S.add_clause([-X[i, j, c]])
            S.add_clause([X[i, j, c] for c in range(3)])
            for c in range(3):
                for d in range(c+1, 3): S.add_clause([-X[i, j, c], -X[i, j, d]])
    EQ = {}
    def eq(e, f):
        key = (min(e, f), max(e, f))
        if key in EQ: return EQ[key]
        v = new(); EQ[key] = v; ys = []
        for c in range(3):
            y = new(); ys.append(y)
            S.add_clause([-y, X[e[0], e[1], c]]); S.add_clause([-y, X[f[0], f[1], c]])
            S.add_clause([y, -X[e[0], e[1], c], -X[f[0], f[1], c]]); S.add_clause([v, -X[e[0], e[1], c], -X[f[0], f[1], c]])
        S.add_clause([-v] + ys)
        return v
    s = 0
    for p in parts:
        seq = []
        for t in range(p):
            seq.append((s+t, s+t)); seq.append((s+(t+1) % p, s+t))
        for t in range(len(seq)):
            S.add_clause([-eq(seq[t], seq[(t+1) % len(seq)])])
        s += p
    it = 0; t0 = time.time()
    while S.solve():
        it += 1
        m = set(l for l in S.get_model() if l > 0)
        col = [[next(c for c in range(3) if X[i, j, c] in m) for j in range(n)] for i in range(n)]
        P = cegar.find_pchp(n, col)
        if P is None:
            print('FOUND', spec, 'iters', it, flush=True)
            for row in col: print(' '.join(map(str, row)))
            return col
        S.add_clause([eq(P[t], P[t+1]) for t in range(len(P)-1)])
        if time.time()-t0 > tl: print('TIMEOUT', spec, it, flush=True); return None
    print('none', spec, 'iters', it, '%.0fs' % (time.time()-t0), flush=True)
if __name__ == '__main__':
    run(sys.argv[1].split(','))
