# SAT decision of PCHP existence for a fixed colouring (path a_{p0} b_{q0} a_{p1} ... b_{q(n-1)}).
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
def sat_pchp(n, col):
    vid = [0]
    def new():
        vid[0] += 1; return vid[0]
    P = [[new() for a in range(n)] for i in range(n)]
    Q = [[new() for b in range(n)] for i in range(n)]
    S = Cadical153()
    def exactly_one(lits):
        S.add_clause(lits)
        for x in range(len(lits)):
            for y in range(x+1, len(lits)): S.add_clause([-lits[x], -lits[y]])
    for i in range(n):
        exactly_one(P[i]); exactly_one(Q[i])
    for a in range(n): exactly_one([P[i][a] for i in range(n)])
    for b in range(n): exactly_one([Q[i][b] for i in range(n)])
    for i in range(n-1):
        for b in range(n):
            for a in range(n):
                for a2 in range(n):
                    if a != a2 and col[a][b] == col[a2][b]:
                        S.add_clause([-P[i][a], -Q[i][b], -P[i+1][a2]])
        for a in range(n):
            for b in range(n):
                for b2 in range(n):
                    if b != b2 and col[a][b] == col[a][b2]:
                        S.add_clause([-Q[i][b], -P[i+1][a], -Q[i+1][b2]])
    if not S.solve(): return None
    m = set(l for l in S.get_model() if l > 0)
    p = [next(a for a in range(n) if P[i][a] in m) for i in range(n)]
    q = [next(b for b in range(n) if Q[i][b] in m) for i in range(n)]
    path = []
    for i in range(n):
        path.append((p[i], q[i]))
        if i < n-1: path.append((p[i+1], q[i]))
    return path
