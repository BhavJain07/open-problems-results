"""Exact gamma_r(G x H) by SAT (CaDiCaL via pysat) -- an independent method from HiGHS MIP.
usage: satdom.py r fileA fileB pairs.txt out.txt [maxpairs]
For each pair: decide 'cover of size K=gGgH-1 exists?' (expect UNSAT) and 'size K+1 exists?'
(expect SAT, witness re-verified by direct distance check)."""
import sys, time
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from prof import load, apsp


def cover_exists(r, DG, DH, K):
    m, n = len(DG), len(DH)
    V = m * n
    var = lambda a, b: a * n + b + 1
    clauses = []
    for a in range(m):
        for b in range(n):
            clauses.append([var(x, y) for x in range(m) if DG[x][a] <= r
                            for y in range(n) if DG[x][a] + DH[y][b] <= r])
    card = CardEnc.atmost(lits=list(range(1, V + 1)), bound=K, top_id=V, encoding=EncType.seqcounter)
    with Cadical153(bootstrap_with=clauses + card.clauses) as s:
        if not s.solve():
            return None
        model = s.get_model()
        D = [(v - 1) // n for v in model if 0 < v <= V] , [(v - 1) % n for v in model if 0 < v <= V]
        cent = list(zip(*D))
        # verify independently
        assert len(cent) <= K
        for a in range(m):
            for b in range(n):
                assert any(DG[x][a] + DH[y][b] <= r for x, y in cent)
        return cent


if __name__ == '__main__':
    r = int(sys.argv[1]); A = load(sys.argv[2]); B = load(sys.argv[3])
    pairs = [tuple(map(int, l.split()[:2])) for l in open(sys.argv[4]) if l.strip()]
    if len(sys.argv) > 6:
        pairs = pairs[:int(sys.argv[6])]
    with open(sys.argv[5], 'w') as out:
        for i, j in pairs:
            G, H = A[i], B[j]
            DG, DH = apsp(G[0], G[3]), apsp(H[0], H[3])
            K = G[1] * H[1] - 1
            t = time.time()
            low = cover_exists(r, DG, DH, K)
            up = cover_exists(r, DG, DH, K + 1)
            opt = (K + 1) if (low is None and up is not None) else ('<=K' if low is not None else '>K+1')
            out.write(f"{i} {j} |G|={G[0]} |H|={H[0]} K={K} size<=K:{'SAT' if low else 'UNSAT'} size<=K+1:{'SAT' if up else 'UNSAT'} opt={opt} t={time.time()-t:.1f}s\n")
            out.flush()
