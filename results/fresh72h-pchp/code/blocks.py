# CEGAR with structure: cross blocks A_i x B_j (i != j cycles) monochromatic.
import sys, time
from pysat.solvers import Cadical153
import cegar
def run(parts, k, maxit=10**6):
    n = sum(parts); r = len(parts)
    owner = []
    for i, p in enumerate(parts): owner += [i]*p
    vid = [0]
    def new():
        vid[0] += 1; return vid[0]
    S = Cadical153()
    # colour variables for each "edge class": intra-cycle edge (i,j) if same owner, else block (oi,oj)
    def cls(i, j):
        return ('e', i, j) if owner[i] == owner[j] else ('b', owner[i], owner[j])
    classes = sorted(set(cls(i, j) for i in range(n) for j in range(n)))
    X = {(q, c): new() for q in classes for c in range(k)}
    for q in classes:
        S.add_clause([X[q, c] for c in range(k)])
        for c in range(k):
            for d in range(c+1, k): S.add_clause([-X[q, c], -X[q, d]])
    EQ = {}
    def eq(e, f):
        q1, q2 = cls(*e), cls(*f)
        if q1 == q2: return None  # always equal
        key = (min(q1, q2), max(q1, q2))
        if key in EQ: return EQ[key]
        v = new(); EQ[key] = v
        ys = []
        for c in range(k):
            y = new(); ys.append(y)
            S.add_clause([-y, X[q1, c]]); S.add_clause([-y, X[q2, c]])
            S.add_clause([y, -X[q1, c], -X[q2, c]]); S.add_clause([v, -X[q1, c], -X[q2, c]])
        S.add_clause([-v] + ys)
        return v
    s = 0
    for p in parts:
        seq = []
        for t in range(p):
            seq.append((s+t, s+t)); seq.append((s+(t+1) % p, s+t))
        L = len(seq)
        for t in range(L):
            v = eq(seq[t], seq[(t+1) % L]); assert v is not None
            S.add_clause([-v])
        s += p
    S.add_clause([X[cls(0, 0), 0]])
    it = 0; t0 = time.time()
    while S.solve():
        it += 1
        m = set(l for l in S.get_model() if l > 0)
        cc = {q: next(c for c in range(k) if X[q, c] in m) for q in classes}
        col = [[cc[cls(i, j)] for j in range(n)] for i in range(n)]
        P = cegar.find_pchp(n, col)
        if P is None:
            print('FOUND', parts, k, 'iters', it, flush=True)
            for row in col: print(' '.join(map(str, row)))
            return col
        lits = []
        triv = False
        for t in range(len(P)-1):
            v = eq(P[t], P[t+1])
            if v is None: triv = True; break
            lits.append(v)
        assert not triv
        S.add_clause(lits)
        if it % 1000 == 0: print('it', it, '%.0fs' % (time.time()-t0), flush=True)
    print('none', parts, k, 'iters', it, '%.0fs' % (time.time()-t0), flush=True)
if __name__ == '__main__':
    run(list(map(int, sys.argv[1].split(','))), int(sys.argv[2]))
