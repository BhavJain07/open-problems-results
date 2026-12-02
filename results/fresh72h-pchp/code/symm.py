# CEGAR with cyclic symmetry: r cycles of half-length p, sigma shifts cycle index by 1.
# a_{i,t} = A-vertex t of cycle i, index i*p+t; same for B. Cycle i: a_{i,0} b_{i,0} a_{i,1} b_{i,1} ...
import sys, time
from pysat.solvers import Cadical153
import cegar
def run(r, p, k, tl=3000, shift=1):
    n = r*p
    def orb(i, j):
        ci, ti = divmod(i, p); cj, tj = divmod(j, p)
        return ((cj-ci) % r, ti, tj) if shift else (ci, cj, ti, tj)
    classes = sorted(set(orb(i, j) for i in range(n) for j in range(n)))
    vid = [0]
    def new():
        vid[0] += 1; return vid[0]
    S = Cadical153()
    X = {(q, c): new() for q in classes for c in range(k)}
    for q in classes:
        S.add_clause([X[q, c] for c in range(k)])
        for c in range(k):
            for d in range(c+1, k): S.add_clause([-X[q, c], -X[q, d]])
    EQ = {}
    def eq(e, f):
        q1, q2 = orb(*e), orb(*f)
        if q1 == q2: return None
        key = (min(q1, q2), max(q1, q2))
        if key in EQ: return EQ[key]
        v = new(); EQ[key] = v; ys = []
        for c in range(k):
            y = new(); ys.append(y)
            S.add_clause([-y, X[q1, c]]); S.add_clause([-y, X[q2, c]])
            S.add_clause([y, -X[q1, c], -X[q2, c]]); S.add_clause([v, -X[q1, c], -X[q2, c]])
        S.add_clause([-v] + ys)
        return v
    for i in range(r):
        s = i*p; seq = []
        for t in range(p):
            seq.append((s+t, s+t)); seq.append((s+(t+1) % p, s+t))
        for t in range(len(seq)):
            v = eq(seq[t], seq[(t+1) % len(seq)])
            if v is None: print('cycle edges in same class: impossible'); return
            S.add_clause([-v])
    S.add_clause([X[orb(0, 0), 0]])
    it = 0; t0 = time.time()
    while S.solve():
        it += 1
        m = set(l for l in S.get_model() if l > 0)
        cc = {q: next(c for c in range(k) if X[q, c] in m) for q in classes}
        col = [[cc[orb(i, j)] for j in range(n)] for i in range(n)]
        try:
            P = cegar.find_pchp(n, col)
        except RuntimeError:
            print('HARD r=%d p=%d k=%d iters %d' % (r, p, k, it), flush=True)
            for row in col: print(' '.join(map(str, row)))
            return col
        if P is None:
            print('FOUND r=%d p=%d k=%d iters %d' % (r, p, k, it), flush=True)
            for row in col: print(' '.join(map(str, row)))
            return col
        lits = [eq(P[t], P[t+1]) for t in range(len(P)-1)]
        if None in lits: print('BUG'); return
        S.add_clause(lits)
        if time.time()-t0 > tl: print('TIMEOUT r=%d p=%d k=%d it %d' % (r, p, k, it), flush=True); return
    print('none r=%d p=%d k=%d iters %d %.0fs' % (r, p, k, it, time.time()-t0), flush=True)
if __name__ == '__main__':
    run(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
